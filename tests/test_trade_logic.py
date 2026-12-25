import pytest
from models import Ship


# Старые шесть сценариев ЛР5, теперь через методы объекта.
def test_buy():
    ship = Ship()
    # Проверяем и результат метода, и изменение состояния объекта.
    assert ship.buy("руда", 3) == 270
    assert ship.cargo == {"руда": 3}


def test_sell():
    ship = Ship(cargo={"топливо": 2})
    assert ship.sell("топливо") == 40
    assert ship.cargo == {"топливо": 1}


def test_add_bought():
    ship = Ship(credits=5000)
    ship.buy("золото", 1)
    assert ship.bought == {"золото"}


def test_expensive_goods():
    assert Ship().expensive_goods() == ["золото"]


def test_buy_unknown_good():
    ship = Ship()
    # Тест успешен, если неверная операция вызывает ValueError.
    with pytest.raises(ValueError):
        ship.buy("алмазы", 2)
    assert ship.cargo == {}


def test_sell_empty_cargo():
    ship = Ship()
    with pytest.raises(ValueError):
        ship.sell("руда")
    assert ship.cargo == {}
