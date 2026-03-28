from config import PRODUCTS, get_position_limit


def test_products_dict_not_empty():
    assert len(PRODUCTS) > 0


def test_known_product_has_position_limit():
    assert "RAINFOREST_RESIN" in PRODUCTS
    assert PRODUCTS["RAINFOREST_RESIN"]["position_limit"] > 0


def test_get_position_limit_known_product():
    assert get_position_limit("RAINFOREST_RESIN") == 50


def test_get_position_limit_unknown_product_returns_default():
    assert get_position_limit("UNKNOWN_PRODUCT") == 20
