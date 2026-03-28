"""
Example Prosperity 4 trader: simple market maker on RAINFOREST_RESIN.

RAINFOREST_RESIN has a stable fair value of ~10,000 SeaShells.
We post bids 1 below fair value and asks 1 above fair value,
sized to stay within the position limit.
"""
from datamodel import Order, TradingState

FAIR_VALUE = 10_000
POSITION_LIMIT = 50


class Trader:
    def run(self, state: TradingState) -> tuple:
        result = {}

        if "RAINFOREST_RESIN" in state.order_depths:
            pos = state.position.get("RAINFOREST_RESIN", 0)
            buy_capacity = POSITION_LIMIT - pos
            sell_capacity = POSITION_LIMIT + pos

            orders = []
            if buy_capacity > 0:
                orders.append(Order("RAINFOREST_RESIN", FAIR_VALUE - 1, buy_capacity))
            if sell_capacity > 0:
                orders.append(Order("RAINFOREST_RESIN", FAIR_VALUE + 1, -sell_capacity))

            result["RAINFOREST_RESIN"] = orders

        return result, 0, state.traderData
