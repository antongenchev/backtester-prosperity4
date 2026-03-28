from datamodel import (
    Listing, Order, OrderDepth, Trade, TradingState,
    Observation, ConversionObservation, ProsperityEncoder,
)
import json


def test_order_creation():
    o = Order("RAINFOREST_RESIN", 9999, 10)
    assert o.symbol == "RAINFOREST_RESIN"
    assert o.price == 9999
    assert o.quantity == 10


def test_order_depth():
    od = OrderDepth()
    od.buy_orders[9999] = 10
    od.sell_orders[10001] = -10
    assert od.buy_orders[9999] == 10
    assert od.sell_orders[10001] == -10


def test_trading_state_serialization():
    state = TradingState(
        traderData="",
        timestamp=0,
        listings={},
        order_depths={},
        own_trades={},
        market_trades={},
        position={},
        observations=Observation({}, {}),
    )
    encoded = json.dumps(state, cls=ProsperityEncoder)
    assert "timestamp" in encoded


def test_conversion_observation_fields():
    co = ConversionObservation(
        bidPrice=100.0,
        askPrice=101.0,
        transportFees=0.5,
        exportTariff=0.1,
        importTariff=0.1,
        sugarPrice=50.0,
        sunlightIndex=7.5,
    )
    assert co.bidPrice == 100.0
    assert co.sunlightIndex == 7.5
