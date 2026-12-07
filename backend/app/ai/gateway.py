import asyncio
import hashlib
import math
import time
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.constants import EMBEDDING_DIMENSION, MIN_ESTIMATED_TOKENS, TOKENS_PER_CHAR_DIVISOR
from app.core.exceptions import AppError
from app.core.logging import get_logger
from app.services.ai_log_service import record_ai_execution

SchemaT = TypeVar("SchemaT", bound=BaseModel)
logger = get_logger("app.ai.gateway")


class AIRateLimitError(Exception):
    """Raised when provider signals HTTP 429 rate limiting."""


class AITimeoutError(Exception):
    """Raised when provider call exceeds configured timeout."""


class GatewayResult(BaseModel):
    """Unified gateway response metadata + validated structured payload."""

    data: Any
    trace_id: str
    provider: str
    model_name: str
    fallback_used: bool
    input_tokens: int
    output_tokens: int
    latency_ms: int


class LLMGateway:
    """Provider-agnostic gateway supporting Gemini (with fallback) and deterministic mock mode."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return max(MIN_ESTIMATED_TOKENS, len(text) // TOKENS_PER_CHAR_DIVISOR)

    @staticmethod
    def deterministic_embedding(text: str, dim: int = EMBEDDING_DIMENSION) -> list[float]:
        """Generate a deterministic normalized 768-dim embedding vector for offline mock mode."""
        tokens = [tok for tok in text.lower().split() if tok]
        vec = [0.0] * dim
        if not tokens:
            vec[0] = 1.0
            return vec
        for tok in tokens:
            digest = hashlib.sha256(tok.encode("utf-8")).digest()
            for offset in range(0, 32, 4):
                idx = int.from_bytes(digest[offset : offset + 2], "big") % dim
                sign = 1.0 if (digest[offset + 2] & 1) == 0 else -1.0
                weight = 1.0 + (digest[offset + 3] / 255.0)
                vec[idx] += sign * weight
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 6) for v in vec]

    async def _invoke_gemini_structured(
        self,
        *,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[SchemaT],
    ) -> tuple[SchemaT, int, int]:
        if not self.settings.GEMINI_API_KEY:
            raise AppError(
                "AI_CONFIG_MISSING",
                "GEMINI_API_KEY is required when AI_PROVIDER=gemini.",
                status_code=503,
            )
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.settings.GEMINI_API_KEY)

        def _call() -> Any:
            return client.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=self.settings.AI_TEMPERATURE,
                ),
            )

        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(_call),
                timeout=self.settings.AI_REQUEST_TIMEOUT_SECONDS,
            )
        except TimeoutError as exc:
            raise AITimeoutError("Gemini request timed out.") from exc
        except Exception as exc:
            msg = str(exc).lower()
            if "429" in msg or "rate limit" in msg or "resource_exhausted" in msg:
                raise AIRateLimitError("Gemini rate limit exceeded.") from exc
            raise

        parsed = response_schema.model_validate_json(response.text)
        usage = getattr(response, "usage_metadata", None)
        in_tok = int(getattr(usage, "prompt_token_count", 0) or self._estimate_tokens(user_prompt))
        out_tok = int(
            getattr(usage, "candidates_token_count", 0) or self._estimate_tokens(response.text)
        )
        return parsed, in_tok, out_tok

    async def generate_structured(
        self,
        *,
        db: Session | None,
        organization_id: UUID,
        agent_name: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[SchemaT],
        mock_factory: Callable[[], Awaitable[SchemaT] | SchemaT],
        workflow_run_id: UUID | None = None,
        prompt_version: str = "v1",
        tool_calls_meta: list[dict[str, Any]] | None = None,
        injection_flagged: bool = False,
        primary_override: Callable[[str], Awaitable[tuple[SchemaT, int, int]]] | None = None,
    ) -> GatewayResult:
        """Execute structured AI call with retries, timeout, fallback, and redacted telemetry."""
        trace_id = str(uuid4())
        started = time.perf_counter()
        use_mock = self.settings.AI_PROVIDER == "mock" and primary_override is None

        if use_mock:
            maybe_coro = mock_factory()
            parsed = await maybe_coro if asyncio.iscoroutine(maybe_coro) else maybe_coro
            validated = response_schema.model_validate(parsed)
            latency_ms = max(1, int((time.perf_counter() - started) * 1000))
            in_tok = self._estimate_tokens(system_prompt + user_prompt)
            out_tok = self._estimate_tokens(validated.model_dump_json())
            model_name = f"mock-{self.settings.GEMINI_PRIMARY_MODEL}"
            record_ai_execution(
                db,
                organization_id=organization_id,
                workflow_run_id=workflow_run_id,
                trace_id=trace_id,
                agent_name=agent_name,
                provider="mock",
                model_name=model_name,
                fallback_used=False,
                prompt_version=prompt_version,
                input_tokens=in_tok,
                output_tokens=out_tok,
                latency_ms=latency_ms,
                status="success",
                tool_calls_meta=tool_calls_meta,
                injection_flagged=injection_flagged,
            )
            logger.info(
                "AI structured execution completed",
                extra={
                    "extra_data": {
                        "trace_id": trace_id,
                        "agent_name": agent_name,
                        "provider": "mock",
                        "model_name": model_name,
                        "latency_ms": latency_ms,
                    }
                },
            )
            return GatewayResult(
                data=validated,
                trace_id=trace_id,
                provider="mock",
                model_name=model_name,
                fallback_used=False,
                input_tokens=in_tok,
                output_tokens=out_tok,
                latency_ms=latency_ms,
            )

        models_to_try = [self.settings.GEMINI_PRIMARY_MODEL, self.settings.GEMINI_FALLBACK_MODEL]
        last_error_code = "AI_PROVIDER_ERROR"

        for idx, model_name in enumerate(models_to_try):
            fallback_used = idx > 0
            for attempt in range(self.settings.AI_MAX_RETRIES):
                try:
                    if primary_override is not None:
                        parsed, in_tok, out_tok = await primary_override(model_name)
                    else:
                        parsed, in_tok, out_tok = await self._invoke_gemini_structured(
                            model_name=model_name,
                            system_prompt=system_prompt,
                            user_prompt=user_prompt,
                            response_schema=response_schema,
                        )
                    validated = response_schema.model_validate(parsed)
                    latency_ms = max(1, int((time.perf_counter() - started) * 1000))
                    record_ai_execution(
                        db,
                        organization_id=organization_id,
                        workflow_run_id=workflow_run_id,
                        trace_id=trace_id,
                        agent_name=agent_name,
                        provider=self.settings.AI_PROVIDER,
                        model_name=model_name,
                        fallback_used=fallback_used,
                        prompt_version=prompt_version,
                        input_tokens=in_tok,
                        output_tokens=out_tok,
                        latency_ms=latency_ms,
                        status="success",
                        tool_calls_meta=tool_calls_meta,
                        injection_flagged=injection_flagged,
                    )
                    return GatewayResult(
                        data=validated,
                        trace_id=trace_id,
                        provider=self.settings.AI_PROVIDER,
                        model_name=model_name,
                        fallback_used=fallback_used,
                        input_tokens=in_tok,
                        output_tokens=out_tok,
                        latency_ms=latency_ms,
                    )
                except AITimeoutError:
                    last_error_code = "AI_PROVIDER_TIMEOUT"
                except AIRateLimitError:
                    last_error_code = "AI_RATE_LIMITED"
                except Exception:
                    last_error_code = "AI_PROVIDER_ERROR"

                if attempt < self.settings.AI_MAX_RETRIES - 1:
                    await asyncio.sleep(min(0.05 * (2**attempt), 1.0))

        latency_ms = max(1, int((time.perf_counter() - started) * 1000))
        record_ai_execution(
            db,
            organization_id=organization_id,
            workflow_run_id=workflow_run_id,
            trace_id=trace_id,
            agent_name=agent_name,
            provider=self.settings.AI_PROVIDER,
            model_name=models_to_try[-1],
            fallback_used=True,
            prompt_version=prompt_version,
            input_tokens=self._estimate_tokens(user_prompt),
            output_tokens=0,
            latency_ms=latency_ms,
            status="failed",
            error_code=last_error_code,
            tool_calls_meta=tool_calls_meta,
            injection_flagged=injection_flagged,
        )
        raise AppError(
            last_error_code,
            "AI provider failed after retries and fallback.",
            status_code=503,
        )

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate 768-dim embeddings via Gemini or deterministic offline mock projection."""
        if not texts:
            return []
        if self.settings.AI_PROVIDER == "mock" or not self.settings.GEMINI_API_KEY:
            return [self.deterministic_embedding(t) for t in texts]

        from google import genai

        client = genai.Client(api_key=self.settings.GEMINI_API_KEY)

        def _embed() -> list[list[float]]:
            vectors: list[list[float]] = []
            for item in texts:
                res = client.models.embed_content(
                    model=self.settings.GEMINI_EMBEDDING_MODEL,
                    contents=item,
                )
                vectors.append(list(res.embeddings[0].values))
            return vectors

        return await asyncio.wait_for(
            asyncio.to_thread(_embed),
            timeout=self.settings.AI_REQUEST_TIMEOUT_SECONDS,
        )
