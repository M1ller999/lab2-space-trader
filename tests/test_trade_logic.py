import trade_data
from trade_logic import buy, sell, add_bought, expensive_goods


def test_buy():
    cargo = {}
    assert buy(cargo, "руда", 3)
    assert cargo == {"руда": 3}


def test_sell():
    cargo = {"топливо": 2}
    assert sell(cargo, "топливо")
    assert cargo == {"топливо": 1}


def test_add_bought():
    bought = set()
    assert add_bought(bought, "золото")
    assert bought == {"золото"}


def test_expensive_goods():
    assert expensive_goods(trade_data.PRICES) == ["золото"]


def test_buy_unknown_good():
    cargo = {}
    assert not buy(cargo, "алмазы", 2)
    assert cargo == {}


def test_sell_empty_cargo():
    cargo = {}
    assert not sell(cargo, "руда")
    assert cargo == {}

