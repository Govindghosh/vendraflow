from decimal import ROUND_HALF_UP, Decimal

MODEL_PRICING_PER_1M_USD: dict[str, tuple[Decimal, Decimal]] = {
    "gemini-2.5-flash": (Decimal("0.15"), Decimal("0.60")),
    "gemini-2.0-flash": (Decimal("0.10"), Decimal("0.40")),
    "text-embedding-004": (Decimal("0.02"), Decimal("0.00")),
    "mock-gemini-2.5-flash": (Decimal("0.15"), Decimal("0.60")),
    "mock-fallback": (Decimal("0.10"), Decimal("0.40")),
}


def estimate_cost_usd(model_name: str, input_tokens: int, output_tokens: int) -> Decimal:
    """Calculate estimated USD token cost deterministically using Decimal."""
    in_rate, out_rate = MODEL_PRICING_PER_1M_USD.get(
        model_name, (Decimal("0.15"), Decimal("0.60"))
    )
    million = Decimal("1000000")
    cost = (Decimal(input_tokens) / million) * in_rate + (
        Decimal(output_tokens) / million
    ) * out_rate
    return cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
