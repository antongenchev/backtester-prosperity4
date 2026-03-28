"""
Prosperity 4 product registry.

Position limits are seeded from Prosperity 3. Update this file each round
when P4 announces new products or revised limits.
"""
from typing import Dict, Any

# Maps product symbol -> configuration dict
# Update position_limit values when P4 announces official limits.
PRODUCTS: Dict[str, Dict[str, Any]] = {
    # --- Prosperity 3 Round 1 products (P4 placeholders) ---
    "RAINFOREST_RESIN": {"position_limit": 50},
    "KELP":             {"position_limit": 50},
    "SQUID_INK":        {"position_limit": 50},

    # --- Prosperity 3 Round 2 products ---
    "CROISSANTS":       {"position_limit": 250},
    "JAMS":             {"position_limit": 350},
    "DJEMBES":          {"position_limit": 60},
    "PICNIC_BASKET1":   {"position_limit": 60},
    "PICNIC_BASKET2":   {"position_limit": 100},

    # --- Prosperity 3 Round 3 products (options) ---
    "VOLCANIC_ROCK":                {"position_limit": 400},
    "VOLCANIC_ROCK_VOUCHER_9500":   {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_9750":   {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10000":  {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10250":  {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10500":  {"position_limit": 200},

    # --- Prosperity 3 Round 4 products (conversion) ---
    "MAGNIFICENT_MACARONS": {"position_limit": 75},
}

_DEFAULT_POSITION_LIMIT = 20


def get_position_limit(symbol: str) -> int:
    """Return position limit for a product, defaulting to 20 if unknown."""
    return PRODUCTS.get(symbol, {}).get("position_limit", _DEFAULT_POSITION_LIMIT)
