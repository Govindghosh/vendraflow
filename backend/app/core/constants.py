from decimal import Decimal

# Application & Protocol Metadata
APP_VERSION = "0.1.0"
DEFAULT_CURRENCY = "USD"
BYTES_PER_MB = 1024 * 1024

# HTTP Headers & Auth Claims
ORG_HEADER_NAME = "X-Organization-Id"
REQUEST_ID_HEADER = "X-Request-Id"
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"
BEARER_TOKEN_TYPE = "bearer"
DEFAULT_JWT_SECRET_FALLBACK = "change-this-super-secret-dev-key-before-production"

# Document Parsing & Vector Retrieval
ALLOWED_DOCUMENT_EXTENSIONS: frozenset[str] = frozenset({"pdf", "txt", "md"})
EMBEDDING_DIMENSION = 768
TOKENS_PER_CHAR_DIVISOR = 4
MIN_ESTIMATED_TOKENS = 1

# Logging & Redaction
SENSITIVE_LOG_KEYS: frozenset[str] = frozenset(
    {
        "authorization",
        "password",
        "password_hash",
        "secret",
        "jwt_secret",
        "jwt_secret_key",
        "jwt_refresh_secret",
        "api_key",
        "gemini_api_key",
        "token",
        "access_token",
        "refresh_token",
        "raw_text",
        "document_body",
        "document_content",
        "prompt_body",
    }
)

# Pagination & Query Limits
DEFAULT_PAGE_SIZE = 20
PO_AND_WORKFLOW_PAGE_SIZE = 25
OBSERVABILITY_PAGE_SIZE = 30
ADMIN_USER_PAGE_SIZE = 50
KB_LIST_PAGE_SIZE = 100
AI_TOOL_SUPPLIERS_LIMIT = 50
SUPPLIER_HISTORY_LIMIT = 10
MAX_PAGE_SIZE_LIMIT = 100

# Model Token Pricing (USD per 1M input/output tokens)
MODEL_PRICING_PER_1M_USD: dict[str, tuple[Decimal, Decimal]] = {
    "gemini-2.5-flash": (Decimal("0.15"), Decimal("0.60")),
    "gemini-2.0-flash": (Decimal("0.10"), Decimal("0.40")),
    "text-embedding-004": (Decimal("0.02"), Decimal("0.00")),
    "mock-gemini-2.5-flash": (Decimal("0.15"), Decimal("0.60")),
    "mock-fallback": (Decimal("0.10"), Decimal("0.40")),
}
DEFAULT_MODEL_PRICING_USD: tuple[Decimal, Decimal] = (Decimal("0.15"), Decimal("0.60"))

# Deterministic Scoring Rules (Decimal)
PAYMENT_TERMS_MISSING_SCORE = Decimal("45.00")
PAYMENT_TERMS_DEFAULT_SCORE = Decimal("65.00")
PAYMENT_TERMS_SCORE_RULES: tuple[tuple[tuple[str, ...], Decimal], ...] = (
    (("net 60",), Decimal("100.00")),
    (("net 45",), Decimal("90.00")),
    (("net 30",), Decimal("80.00")),
    (("net 15",), Decimal("60.00")),
    (("advance", "cod", "prepaid"), Decimal("25.00")),
)

AVAILABILITY_DEFAULT_SCORE = Decimal("50")
AVAILABILITY_SCORE_TABLE: dict[str, Decimal] = {
    "in_stock": Decimal("100"),
    "limited": Decimal("65"),
    "backorder": Decimal("20"),
}

SUPPLIER_RISK_DEFAULT_SCORE = Decimal("50")
SUPPLIER_RISK_SCORE_TABLE: dict[str, Decimal] = {
    "low": Decimal("100"),
    "medium": Decimal("65"),
    "high": Decimal("25"),
}

SUPPLIER_COMPARE_WEIGHTS: dict[str, Decimal] = {
    "rating": Decimal("0.35"),
    "delivery": Decimal("0.35"),
    "lead": Decimal("0.15"),
    "risk": Decimal("0.15"),
}
