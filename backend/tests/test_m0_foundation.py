import logging
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import BaseModel

from app.ai.gateway import AIRateLimitError, LLMGateway
from app.ai.pricing import estimate_cost_usd
from app.core.config import Settings
from app.core.exceptions import TenantIsolationError
from app.core.logging import RedactingJsonFormatter
from app.models.ai_log import AIExecutionLog
from app.repositories.base import TenantRepository


class SampleStructuredOutput(BaseModel):
    vendor_name: str
    item_count: int


def test_effective_database_url_normalizes_postgres_scheme():
    neon_settings = Settings(
        _env_file=None,
        DATABASE_URL="postgresql://user:pass@ep-demo.aws.neon.tech/neondb?sslmode=require",
    )
    assert neon_settings.effective_database_url.startswith("postgresql+psycopg://")

    heroku_settings = Settings(_env_file=None, DATABASE_URL="postgres://u:p@host/db")
    assert heroku_settings.effective_database_url == "postgresql+psycopg://u:p@host/db"


def test_health_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["data"]["status"] == "ok"
    assert body["data"]["db"] == "up"
    assert "request_id" in body["meta"]


def test_tenant_repository_enforces_organization_isolation(db_session):
    org_a = uuid4()
    org_b = uuid4()
    log_a = AIExecutionLog(
        organization_id=org_a,
        trace_id="trace-a",
        agent_name="extraction",
        provider="mock",
        model_name="mock-gemini-2.5-flash",
        status="success",
    )
    db_session.add(log_a)
    db_session.commit()
    db_session.refresh(log_a)

    repo = TenantRepository(db_session, AIExecutionLog)

    with pytest.raises(TenantIsolationError):
        repo.get_by_id(None, log_a.id)

    assert repo.get_by_id(org_b, log_a.id) is None
    assert repo.get_by_id(org_a, log_a.id) is not None
    items_b, total_b = repo.list_paginated(org_b)
    assert total_b == 0
    assert items_b == []


def test_redacting_json_formatter_strips_secrets():
    formatter = RedactingJsonFormatter()
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Bearer secret-jwt-token-123 user@example.com",
        args=(),
        exc_info=None,
    )
    record.extra_data = {"raw_text": "CONFIDENTIAL_DOC_BODY", "agent_name": "extraction"}
    output = formatter.format(record)
    assert "secret-jwt-token-123" not in output
    assert "user@example.com" not in output
    assert "CONFIDENTIAL_DOC_BODY" not in output
    assert "[REDACTED]" in output


def test_deterministic_cost_calculation():
    cost = estimate_cost_usd("gemini-2.5-flash", input_tokens=1000, output_tokens=500)
    assert isinstance(cost, Decimal)
    assert cost == Decimal("0.000450")


async def test_llm_gateway_mock_and_redacted_logging(db_session):
    org_id = uuid4()
    gateway = LLMGateway(Settings(AI_PROVIDER="mock"))
    result = await gateway.generate_structured(
        db=db_session,
        organization_id=org_id,
        agent_name="document_extraction",
        system_prompt="Extract fields",
        user_prompt="CONFIDENTIAL_PRICE_SECRET quote body",
        response_schema=SampleStructuredOutput,
        mock_factory=lambda: SampleStructuredOutput(vendor_name="Apex Steel", item_count=3),
    )
    assert result.data.vendor_name == "Apex Steel"
    assert result.fallback_used is False

    logs = db_session.query(AIExecutionLog).all()
    assert len(logs) == 1
    assert logs[0].organization_id == org_id
    assert logs[0].status == "success"
    assert "CONFIDENTIAL_PRICE_SECRET" not in str(logs[0].tool_calls_json)


async def test_llm_gateway_retries_and_falls_back_on_rate_limit(db_session):
    org_id = uuid4()
    settings = Settings(AI_PROVIDER="gemini", AI_MAX_RETRIES=2)
    gateway = LLMGateway(settings)
    calls: list[str] = []

    async def flaky_provider(model_name: str):
        calls.append(model_name)
        if model_name == settings.GEMINI_PRIMARY_MODEL:
            raise AIRateLimitError("429")
        return SampleStructuredOutput(vendor_name="Fallback OK", item_count=1), 100, 50

    result = await gateway.generate_structured(
        db=db_session,
        organization_id=org_id,
        agent_name="policy_verification",
        system_prompt="Verify",
        user_prompt="Check policy",
        response_schema=SampleStructuredOutput,
        mock_factory=lambda: SampleStructuredOutput(vendor_name="Unused", item_count=0),
        primary_override=flaky_provider,
    )
    assert result.fallback_used is True
    assert result.model_name == settings.GEMINI_FALLBACK_MODEL
    assert calls == [
        settings.GEMINI_PRIMARY_MODEL,
        settings.GEMINI_PRIMARY_MODEL,
        settings.GEMINI_FALLBACK_MODEL,
    ]


async def test_deterministic_mock_embedding_dimensions():
    gateway = LLMGateway(Settings(AI_PROVIDER="mock"))
    vectors = await gateway.embed_texts(["procurement approval threshold policy"])
    assert len(vectors) == 1
    assert len(vectors[0]) == 768
