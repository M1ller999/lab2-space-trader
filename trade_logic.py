import trade_data


def buy(cargo, goods, qty):
    if goods not in trade_data.PRICES or qty <= 0:
        return False

    cargo[goods] = cargo.get(goods, 0) + qty
    return True


def sell(cargo, goods):
    if goods not in cargo or cargo[goods] == 0:
        return False

    cargo[goods] -= 1
    if cargo[goods] == 0:
        del cargo[goods]
    return True


def add_bought(bought, good):# Функция запоминает название товара, который игрок хотя бы раз купил
    if good not in trade_data.PRICES:
        return False

    bought.add(good)# Множество add добавляет товар; повторяющиеся названия не дублируются
    return True


def expensive_goods(prices):
    return [good for good, price in prices.items() if price > 2000]

