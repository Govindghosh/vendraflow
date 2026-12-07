from decimal import ROUND_HALF_UP, Decimal

from app.core.constants import DEFAULT_MODEL_PRICING_USD, MODEL_PRICING_PER_1M_USD


def estimate_cost_usd(model_name: str, input_tokens: int, output_tokens: int) -> Decimal:
    """Calculate estimated USD token cost deterministically using Decimal."""
    in_rate, out_rate = MODEL_PRICING_PER_1M_USD.get(model_name, DEFAULT_MODEL_PRICING_USD)
    million = Decimal("1000000")
    cost = (Decimal(input_tokens) / million) * in_rate + (
        Decimal(output_tokens) / million
    ) * out_rate
    return cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
