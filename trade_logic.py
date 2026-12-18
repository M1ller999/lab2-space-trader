import trade_data


def buy(cargo, goods, qty):
    if goods not in trade_data.PRICES or qty <= 0:
        return False

    # get(ключ, 0) возвращает количество товара или 0, если ключа ещё нет.
    cargo[goods] = cargo.get(goods, 0) + qty
    return True


def sell(cargo, goods):
    if goods not in cargo or cargo[goods] == 0:
        return False

    cargo[goods] -= 1
    if cargo[goods] == 0:
        # del удаляет из словаря пару ключ — значение.
        del cargo[goods]
    return True


def add_bought(bought, good):# Функция запоминает название товара, который игрок хотя бы раз купил
    if good not in trade_data.PRICES:
        return False

    bought.add(good)# Множество add добавляет товар; повторяющиеся названия не дублируются
    return True


def expensive_goods(prices):
    # items() даёт пары (ключ, значение). В новый список попадает good, если цена больше 2000.
    return [good for good, price in prices.items() if price > 2000]



# 5: списковое включение с одним условием.
def cargo_goods(cargo):
    # Перебираем пары (товар, количество); в список записываем только названия товаров с qty > 0.
    return [good for good, qty in cargo.items() if qty > 0]


# 5: список товаров, для покупки одной единицы которых хватит денег и места.
def available_purchases(prices, credits, cargo):
    # values() даёт количества всех товаров, sum() складывает их. Вычитаем занятые места.
    free_space = trade_data.MAX_CARGO - sum(cargo.values())
    # and требует выполнения обоих условий: цена не выше баланса и есть свободное место.
    return [good for good, price in prices.items() if price <= credits and free_space > 0]


# 5: списковое включение без условия.
def planet_names(planet_map):
    # При переборе словаря получаем его ключи, то есть названия планет.
    return [planet for planet in planet_map]
