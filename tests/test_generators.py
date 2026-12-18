import pytest
import trade_data
from trade_logic import cargo_goods, available_purchases, planet_names


# Каждый кортеж — аргументы одного запуска теста: входной словарь и ожидаемый список.
@pytest.mark.parametrize("cargo, expected", [
    ({}, []),
    ({"руда": 3, "топливо": 0}, ["руда"]),
    ({"руда": 2, "кристаллы": 1}, ["руда", "кристаллы"]),
])
def test_cargo_goods(cargo, expected):
    # Сравниваем результат функции с ожидаемым списком; пустой трюм и нулевое количество тоже проверяются.
    assert cargo_goods(cargo) == expected


# Пять запусков с разными балансами и трюмом, включая полный трюм и граничную цену.
@pytest.mark.parametrize("credits, cargo, expected", [
    (1000, {}, ["топливо", "руда", "кристаллы"]),
    (90, {}, ["топливо", "руда"]),
    (39, {}, []),
    (5000, {}, ["топливо", "руда", "кристаллы", "золото"]),
    (5000, {"руда": 10}, []),
])
def test_available_purchases(credits, cargo, expected):
    goods = available_purchases(trade_data.PRICES, credits, cargo)
    assert goods == expected
    # all проверяет, что цена каждого товара из результата не превышает баланс.
    assert all(trade_data.PRICES[good] <= credits for good in goods)


# Проверяем пустую карту, одну планету и полный словарь планет.
@pytest.mark.parametrize("planet_map, expected", [
    ({}, []),
    ({"земля": 10}, ["земля"]),
    (trade_data.PLANETS, ["земля", "марс", "венера"]),
])
def test_planet_names(planet_map, expected):
    assert planet_names(planet_map) == expected
