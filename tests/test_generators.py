import pytest
import trade_data
from models import Ship, Planet
from game import Game


# expected — список, который должен получиться для каждого набора данных.
@pytest.mark.parametrize("cargo, expected", [
    ({}, []),
    ({"руда": 3, "топливо": 0}, ["руда"]),
    ({"руда": 2, "кристаллы": 1}, ["руда", "кристаллы"]),
])
def test_cargo_goods(cargo, expected):
    assert Ship(cargo=cargo).cargo_goods() == expected


@pytest.mark.parametrize("credits, cargo, expected", [
    (1000, {}, ["топливо", "руда", "кристаллы"]),
    (90, {}, ["топливо", "руда"]),
    (39, {}, []),
    (5000, {}, ["топливо", "руда", "кристаллы", "золото"]),
    (5000, {"руда": 10}, []),
])
def test_available_purchases(credits, cargo, expected):
    ship = Ship(credits=credits, cargo=cargo)
    goods = ship.available_purchases()
    assert goods == expected
    # all проверяет, что каждый товар из результата доступен по деньгам.
    assert all(trade_data.PRICES[good] <= ship.credits for good in goods)


@pytest.mark.parametrize("planet_map, expected", [
    ({}, []),
    ({"земля": 10}, ["земля"]),
    (trade_data.PLANETS, ["земля", "марс", "венера"]),
])
def test_planet_names(monkeypatch, planet_map, expected):
    # Подменяем карту только на время теста.
    # Конструктору корабля нужна Земля; меняем карту после создания Game.
    game = Game()
    planets = {name: Planet(name, trade_data.PRICES, cost)
               for name, cost in planet_map.items()}
    # monkeypatch временно подменяет атрибут и восстанавливает его после теста.
    monkeypatch.setattr(game, "_planets", planets)
    assert game.planet_names() == expected
