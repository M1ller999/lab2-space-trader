import pytest
import trade_data
from models import Planet, Cargo, Ship, FastShip


def test_str():
    planet = Planet("марс", trade_data.PRICES, 20)
    cargo = Cargo("руда", 3)
    # assert проверяет условие; если оно ложно, тест падает с AssertionError.
    assert str(planet) == "марс"
    assert str(cargo) == "руда: 3 ед."
    assert str(Ship()) == "Обычный корабль"
    assert str(FastShip()) == "Быстрый корабль"


# parametrize запускает один тест с каждым набором аргументов из списка.
@pytest.mark.parametrize("good, qty, credits, free", [
    ("руда", 3, 730, 7),
    ("топливо", 10, 600, 0),
    ("кристаллы", 1, 850, 9),
])
def test_deal(good, qty, credits, free):
    ship = Ship()
    ship.buy(good, qty)
    assert ship.credits == credits
    assert ship.capacity() == free
    assert ship.cargo[good] == qty
    price = ship.sell(good)
    assert price == trade_data.PRICES[good]
    assert ship.credits == credits + price
    assert ship.capacity() == free + 1
    assert ship.cargo == ({good: qty - 1} if qty > 1 else {})


# Передаём сами классы, чтобы проверить общий метод fly у обоих кораблей.
@pytest.mark.parametrize("ship_class, cost, hours", [
    (Ship, 20, 2),
    (FastShip, 40, 1),
])
def test_fly(ship_class, cost, hours):
    # Создаём объект класса, который пришёл параметром в тест.
    ship = ship_class()
    mars = Planet("марс", trade_data.PRICES, 20)
    # Один и тот же вызов работает по-разному для двух классов.
    # isinstance учитывает наследование: FastShip тоже является Ship.
    assert isinstance(ship, Ship)
    assert ship.fly(mars) == hours
    assert ship.fuel == 100 - cost
    assert ship.planet == "марс"


@pytest.mark.parametrize("ship_class", [Ship, FastShip])
def test_fly_without_fuel(ship_class):
    ship = ship_class(fuel=10)
    state = ship.to_state()
    # raises проверяет, что внутри блока возникает ожидаемое исключение.
    with pytest.raises(ValueError):
        ship.fly(Planet("марс", trade_data.PRICES, 20))
    assert ship.to_state() == state


@pytest.mark.parametrize("kwargs", [
    {"credits": -1}, {"fuel": -1}, {"cargo": {"руда": -1}},
    {"cargo": {"руда": 11}}, {"credits": True}, {"fuel": 1.5},
])
def test_invalid_ship(kwargs):
    with pytest.raises(ValueError):
        # ** распаковывает словарь в именованные аргументы конструктора.
        Ship(**kwargs)


@pytest.mark.parametrize("name, value", [
    ("credits", -1), ("fuel", -1), ("cargo", {}),
])
def test_read_only_properties(name, value):
    ship = Ship()
    with pytest.raises(AttributeError):
        # setattr присваивает атрибут по имени из строки; без сеттера property это вызовет ошибку.
        setattr(ship, name, value)


def test_cargo_copy():
    original = {"руда": 3}
    ship = Ship(cargo=original)
    original["руда"] = 0
    # Меняем полученную копию и проверяем, что внутренний словарь не изменился.
    copy = ship.cargo
    copy["руда"] = -100
    assert ship.cargo == {"руда": 3}


def test_market_copy():
    market = {"руда": 90}
    planet = Planet("марс", market, 20)
    market["руда"] = 0
    planet.market["руда"] = -100
    assert planet.market == {"руда": 90}


@pytest.mark.parametrize("good, qty", [
    ("золото", 1), ("руда", 11), ("руда", -1), ("руда", 0), ("руда", 1.5),
])
def test_invalid_buy_does_not_change_state(good, qty):
    ship = Ship()
    before = ship.to_state()
    with pytest.raises(ValueError):
        ship.buy(good, qty)
    assert ship.to_state() == before


def test_repeated_purchase():
    ship = Ship()
    ship.buy("руда", 1)
    ship.buy("руда", 2)
    assert ship.bought == {"руда"}
    assert ship.cargo == {"руда": 3}


def test_same_planet():
    ship = Ship()
    with pytest.raises(ValueError):
        ship.fly(Planet("земля", trade_data.PRICES, 10))
    assert ship.fuel == 100
