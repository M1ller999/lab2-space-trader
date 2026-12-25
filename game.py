import trade_data
# from ... import импортирует конкретные классы из другого модуля.
from models import Planet, Cargo, Ship, FastShip
from storage import Storage


class Game:
    def __init__(self, path="trader.json"):
        # Game хранит другие объекты как свои атрибуты (композиция).
        self._storage = Storage(path)
        self._ship = Ship()
        # Словарное включение: название планеты становится ключом, объект Planet — значением.
        self._planets = {
            name: Planet(name, trade_data.PRICES, cost)
            for name, cost in trade_data.PLANETS.items()
        }

    def show_help(self):
        print("Команды:")
        print("  prices       - показать товары и цены")
        print("  buy <товар> <кол-во> - купить товар")
        print("  sell <товар> - продать одну единицу товара")
        print("  status       - показать состояние корабля")
        print("  expensive    - товары дороже 2000 кредитов")
        print("  market       - показать доступные покупки и планеты")
        print("  fly <планета> - перелететь на другую планету")
        print("  ship normal  - обычный корабль")
        print("  ship fast    - быстрый корабль")
        print("  save         - сохранить игру")
        print("  load         - загрузить игру")
        print("  help         - показать команды")
        print("  exit         - выйти из игры")

    def show_prices(self):
        print("Товары и цены:")
        for good, price in self._ship.market.items():
            print(f"  {good}: {price} кредитов")

    def show_status(self):
        # При подстановке объекта в f-строку вызывается его __str__.
        print(f"Корабль: {self._ship}")
        print(f"Кредиты: {self._ship.credits}")
        print(f"Топливо корабля: {self._ship.fuel}")
        print(f"Планета: {self._ship.planet}")
        print(f"Груз: {trade_data.MAX_CARGO - self._ship.capacity()} из {trade_data.MAX_CARGO}")
        goods = self._ship.cargo_goods()
        if goods:
            for good in goods:
                print(f"  {Cargo(good, self._ship.cargo[good])}")
        else:
            print("  Трюм пуст.")
        # join соединяет строки через разделитель; if/else здесь выбирает одно из двух значений.
        print("Купленные товары:", ", ".join(sorted(self._ship.bought)) if self._ship.bought else "нет")

    def planet_names(self):
        # Списковое включение без условия: берём имя каждого объекта.
        return [planet.name for planet in self._planets.values()]

    def show_market(self):
        print("Доступные покупки:")
        goods = self._ship.available_purchases()
        for good in goods:
            print(f"  {good}: {self._ship.market[good]} кредитов")
        if not goods:
            print("  Нет доступных покупок.")
        print("Планеты (обычный / быстрый расход):")
        for name in self.planet_names():
            planet = self._planets[name]
            print(f"  {planet}: {planet.fuel_cost} / {planet.fuel_cost * 2} ед. топлива")

    def fly(self, name):
        if name not in self._planets:
            raise ValueError("Такой планеты нет. Введите market.")
        # Один вызов fly работает для Ship и FastShip — полиморфизм.
        hours = self._ship.fly(self._planets[name])
        print(f"Вы прибыли на планету {self._ship.planet}. Время полёта: {hours} ч.")

    def change_ship(self, kind):
        if kind == "normal":
            # Класс тоже можно хранить в переменной, чтобы потом создать нужный объект.
            ship_class = Ship
        elif kind == "fast":
            ship_class = FastShip
        else:
            raise ValueError("Формат: ship normal или ship fast")
        # Переносим прежнее состояние в объект выбранного класса.
        self._ship = ship_class.from_state(self._ship.to_state())
        print(f"Выбран корабль: {self._ship}")

    def save(self):
        self._storage.save(self._ship.to_state())
        print("Игра сохранена.")

    def load(self):
        # type() сохраняет выбранный класс при ручной загрузке.
        # type возвращает фактический класс объекта, а from_state создаёт его из словаря.
        self._ship = type(self._ship).from_state(self._storage.load())

    def run(self):
        # try выполняет код, except перехватывает указанные исключения.
        try:
            self.load()
        except FileNotFoundError:
            # pass ничего не делает: отсутствие сохранения при первом запуске допустимо.
            pass
        except (OSError, ValueError):
            print("Не удалось загрузить сохранение. Начинаем новую игру.")

        print("Добро пожаловать на борт, торговец!")
        self.show_help()
        # Бесконечный цикл работает до break.
        while True:
            try:
                # strip убирает пробелы по краям, lower переводит буквы в нижний регистр.
                command = input("> ").strip().lower()
                if command == "exit":
                    print("Конец смены. Удачных полётов!")
                    break
                elif command == "help":
                    self.show_help()
                elif command == "status":
                    self.show_status()
                elif command == "prices":
                    self.show_prices()
                elif command == "market":
                    self.show_market()
                elif command == "expensive":
                    goods = self._ship.expensive_goods()
                    print("Товары дороже 2000:", ", ".join(goods) if goods else "нет")
                elif command == "save":
                    self.save()
                elif command == "load":
                    self.load()
                    print("Игра загружена.")
                # startswith проверяет начало строки, срез [4:] берёт остаток после команды.
                elif command.startswith("fly "):
                    self.fly(command[4:].strip())
                elif command.startswith("ship "):
                    self.change_ship(command[5:].strip())
                elif command.startswith("buy "):
                    # split разбивает строку по пробелам, len считает полученные части.
                    parts = command.split()
                    if len(parts) != 3:
                        raise ValueError("Формат: buy <товар> <количество>")
                    good = parts[1]
                    try:
                        # int преобразует строку в целое число, при неверном вводе возникает ValueError.
                        qty = int(parts[2])
                    except ValueError:
                        print("Количество должно быть числом.")
                        # continue пропускает остаток текущей итерации цикла.
                        continue
                    total = self._ship.buy(good, qty)
                    print(f"Куплено: {good} — {qty} ед. за {total} кредитов.")
                elif command.startswith("sell "):
                    parts = command.split()
                    if len(parts) != 2:
                        raise ValueError("Формат: sell <товар>")
                    good = parts[1]
                    price = self._ship.sell(good)
                    print(f"Продана 1 ед. товара «{good}» за {price} кредитов.")
                else:
                    print("Неизвестная команда. Напишите help.")
            except FileNotFoundError:
                print("Файл сохранения не найден.")
            except OSError:
                print("Ошибка работы с файлом.")
            # as error сохраняет объект исключения, чтобы вывести его сообщение.
            except ValueError as error:
                print(error)
            except (EOFError, KeyboardInterrupt):
                print("\nКонец смены.")
                break
