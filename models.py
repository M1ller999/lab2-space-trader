import trade_data


# class описывает тип объекта, а Planet(...) создаёт конкретную планету.
class Planet:
    # __init__ вызывается при создании объекта, self — сам объект.
    def __init__(self, name, market, fuel_cost):
        # isinstance проверяет тип, not name проверяет пустую строку.
        if not isinstance(name, str) or not name:
            raise ValueError("Неверное название планеты.")
        # type проверяет точный тип (например, bool здесь не подходит).
        if type(fuel_cost) is not int or fuel_cost < 0:
            raise ValueError("Неверный расход топлива.")
        # any возвращает True, если хотя бы один товар или цена не подходят.
        if not isinstance(market, dict) or any(
                good not in trade_data.GOODS or type(price) is not int or price <= 0
                for good, price in market.items()):
            raise ValueError("Неверный рынок.")
        # Один знак _ обозначает внутренний атрибут по соглашению Python.
        self._name = name
        self._market = market.copy()
        self._fuel_cost = fuel_cost

    # property позволяет читать значение через planet.name, без вызова name().
    @property
    def name(self):
        return self._name

    @property
    def market(self):
        # Копия словаря защищает рынок от изменений снаружи.
        return self._market.copy()

    @property
    def fuel_cost(self):
        return self._fuel_cost

    # Этот метод Python вызывает при str(), print() и выводе через f-строку.
    def __str__(self):
        return self._name


class Cargo:
    def __init__(self, good, quantity):
        if good not in trade_data.GOODS:
            raise ValueError("Такого товара нет.")
        if type(quantity) is not int or quantity < 0:
            raise ValueError("Неверное количество товара.")
        self._good = good
        self._quantity = quantity

    @property
    def good(self):
        return self._good

    @property
    def quantity(self):
        return self._quantity

    def __str__(self):
        # f-строка подставляет значения выражений в фигурных скобках.
        return f"{self.good}: {self.quantity} ед."


class Ship:
    def __init__(self, credits=trade_data.START_CREDITS,
                 fuel=trade_data.START_FUEL, cargo=None,
                 planet=trade_data.START_PLANET, bought=None):
        # self — конкретный объект корабля. Подчёркивание обозначает внутренние данные.
        if type(credits) is not int or credits < 0:
            raise ValueError("Неверное количество кредитов.")
        if type(fuel) is not int or fuel < 0:
            raise ValueError("Неверное количество топлива.")
        if not isinstance(planet, str) or planet not in trade_data.PLANETS:
            raise ValueError("Такой планеты нет.")
        # None означает, что аргумент не передали. Пустой словарь создаём отдельно для каждого корабля.
        if cargo is None:
            cargo = {}
        if not isinstance(cargo, dict):
            raise ValueError("Неверный трюм.")
        if bought is None:
            bought = []
        # all возвращает True, только если условие выполнено для всех элементов.
        if not isinstance(bought, list) or not all(
                isinstance(good, str) and good in trade_data.GOODS for good in bought):
            raise ValueError("Неверный список покупок.")

        self._credits = credits
        self._fuel = fuel
        self._planet = Planet(planet, trade_data.PRICES, trade_data.PLANETS[planet])
        # set — множество, одинаковые товары в нём не повторяются.
        self._bought = set(bought)
        # Словарное включение: для каждой пары товар/количество создаём объект Cargo.
        self._cargo = {good: Cargo(good, qty) for good, qty in cargo.items()}
        if self.capacity() < 0:
            raise ValueError("Трюм переполнен.")

    # @property позволяет читать значение без скобок. Сеттера нет — запись запрещена.
    @property
    def credits(self):
        return self._credits

    @property
    def fuel(self):
        return self._fuel

    @property
    def planet(self):
        return self._planet.name

    @property
    def cargo(self):
        # Новый словарь количеств, а не ссылка на внутренние объекты Cargo.
        return {good: item.quantity for good, item in self._cargo.items()}

    @property
    def bought(self):
        # copy возвращает отдельное множество, а не ссылку на исходное.
        return self._bought.copy()

    @property
    def market(self):
        return self._planet.market

    def capacity(self):
        # Количество свободных мест в трюме.
        # values даёт значения словаря, sum складывает количества из генераторного выражения.
        return trade_data.MAX_CARGO - sum(item.quantity for item in self._cargo.values())

    def buy(self, good, qty):
        prices = self.market
        if good not in prices:
            # raise вызывает исключение, дальнейший код метода не выполняется.
            raise ValueError("Такого товара нет. Введите prices.")
        if type(qty) is not int or qty <= 0:
            raise ValueError("Количество должно быть больше нуля.")
        if qty > self.capacity():
            raise ValueError("В трюме не хватает места.")
        total = prices[good] * qty
        if total > self._credits:
            raise ValueError("Не хватает кредитов.")

        # get берёт значение по ключу, а если ключа нет — возвращает 0.
        current = self.cargo.get(good, 0)
        self._cargo[good] = Cargo(good, current + qty)
        # -= означает вычесть значение и записать результат в тот же атрибут.
        self._credits -= total
        self._bought.add(good)
        return total

    def sell(self, good):
        if good not in self.market:
            raise ValueError("Такого товара нет.")
        qty = self.cargo.get(good, 0)
        if qty == 0:
            raise ValueError("Этого товара нет в трюме.")
        if qty == 1:
            # del удаляет пару ключ/значение из словаря.
            del self._cargo[good]
        else:
            self._cargo[good] = Cargo(good, qty - 1)
        price = self.market[good]
        self._credits += price
        return price

    def cargo_goods(self):
        # Списковое включение из ЛР5 теперь находится внутри метода.
        # Списковое включение: что добавить, откуда взять, при каком условии.
        return [good for good, qty in self.cargo.items() if qty > 0]

    def available_purchases(self):
        # items возвращает пары ключ/значение; and требует выполнения обоих условий.
        return [good for good, price in self.market.items()
                if price <= self.credits and self.capacity() > 0]

    def expensive_goods(self):
        return [good for good, price in self.market.items() if price > 2000]

    # _ в начале имени метода означает, что он предназначен для внутреннего использования.
    def _travel(self, target, cost, hours):
        if target.name not in trade_data.PLANETS:
            raise ValueError("Такой планеты нет.")
        if target.name == self.planet:
            raise ValueError("Вы уже на этой планете.")
        if self._fuel < cost:
            raise ValueError("Не хватает топлива.")
        self._fuel -= cost
        self._planet = target
        # return завершает метод и отдаёт результат вызывающему коду.
        return hours

    def fly(self, target):
        return self._travel(target, target.fuel_cost, 2)

    def to_state(self):
        # Превращаем объект в обычные данные для JSON (формат ЛР5).
        return {
            "credits": self.credits,
            "fuel": self.fuel,
            "cargo": self.cargo,
            "planet": self.planet,
            # sorted возвращает список: множество напрямую в JSON не записывается.
            "bought": sorted(self.bought),
        }

    # classmethod получает класс в cls вместо экземпляра в self.
    @classmethod
    def from_state(cls, state):
        # cls — класс, через который вызвали метод (Ship или FastShip).
        if not isinstance(state, dict) or not all(
                key in state for key in ("credits", "fuel", "cargo", "planet")):
            raise ValueError("В сохранении отсутствуют данные.")
        if not isinstance(state["cargo"], dict) or not isinstance(state.get("bought", []), list):
            raise ValueError("Неверный формат сохранения.")
        # cls(...) создаёт объект именно того класса, у которого вызвали from_state.
        return cls(credits=state["credits"], fuel=state["fuel"],
                   cargo=state["cargo"], planet=state["planet"],
                   bought=state.get("bought", []))

    def __str__(self):
        return "Обычный корабль"


# Ship в скобках — родительский класс. Его методы доступны и в FastShip.
class FastShip(Ship):
    def __init__(self, credits=trade_data.START_CREDITS,
                 fuel=trade_data.START_FUEL, cargo=None,
                 planet=trade_data.START_PLANET, bought=None):
        # super() вызывает конструктор родителя, не дублируя его код.
        super().__init__(credits, fuel, cargo, planet, bought)

    def fly(self, target):
        # Переопределение: тот же метод, но расход вдвое выше и полёт быстрее.
        return self._travel(target, target.fuel_cost * 2, 1)

    def __str__(self):
        return "Быстрый корабль"
