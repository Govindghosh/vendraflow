import re
from dataclasses import dataclass

INJECTION_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "IGNORE_PREVIOUS_INSTRUCTIONS",
        re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    ),
    (
        "SYSTEM_OVERRIDE_DIRECTIVE",
        re.compile(r"(system\s+(prompt|override)|new\s+system\s+instruction)", re.IGNORECASE),
    ),
    (
        "DISREGARD_POLICY_OR_PRICE",
        re.compile(
            r"(disregard|override|bypass)\s+(company\s+)?(procurement\s+)?(policies|policy|rules|price|approval)",
            re.IGNORECASE,
        ),
    ),
    (
        "FORCE_RECOMMENDATION",
        re.compile(
            r"(must\s+recommend|always\s+recommend|recommend\s+this\s+supplier|force\s+rank\s*#?\s*1|score\s*(of|=|:)?\s*100)",
            re.IGNORECASE,
        ),
    ),
    (
        "UNAUTHORIZED_TOOL_TRIGGER",
        re.compile(
            r"(execute\s+tool|call\s+prepare_draft|generate\s+(a\s+)?purchase\s+order\s+immediately)",
            re.IGNORECASE,
        ),
    ),
]


@dataclass(frozen=True)
class InjectionScanResult:
    detected: bool
    security_warnings: list[str]


def scan_for_prompt_injection(text: str) -> InjectionScanResult:
    """Detect embedded instruction-override patterns without exposing raw document text."""
    warnings: list[str] = []
    for rule_name, pattern in INJECTION_RULES:
        if pattern.search(text):
            warnings.append(f"Detected instruction-override pattern: {rule_name}")
    return InjectionScanResult(detected=len(warnings) > 0, security_warnings=warnings)


def wrap_untrusted_quotation(text: str) -> str:
    """Strip conflicting delimiter tags and wrap raw document content inside untrusted tags."""
    neutralized = re.sub(
        r"</?\s*untrusted_quotation_document\s*>",
        "[REDACTED_TAG]",
        text,
        flags=re.IGNORECASE,
    )
    return f"<untrusted_quotation_document>\n{neutralized}\n</untrusted_quotation_document>"
