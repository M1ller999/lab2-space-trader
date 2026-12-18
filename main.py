# Лабораторная работа 5, вариант 77
# Симулятор космической торговли

import trade_data
from trade_logic import buy, sell, add_bought, expensive_goods
# 5: импортируем новые функции по имени, чтобы вызывать их без trade_logic.
from trade_logic import cargo_goods, available_purchases, planet_names
from storage import load_trader, save_trader

# Относительный путь: файл ищется в текущей рабочей папке.
SAVE_FILE = "trader.json"


def show_help():
    print("Команды:")
    print("  prices       - показать товары и цены")
    print("  buy <товар> <кол-во> - купить товар")
    print("  sell <товар> - продать одну единицу товара")
    print("  status       - показать кредиты и груз")
    print("  expensive    - товары дороже 2000 кредитов")
    print("  market       - показать доступные покупки и планеты")
    print("  fly <планета> - перелететь на другую планету")
    print("  save         - сохранить игру")
    print("  load         - загрузить игру")
    print("  help         - показать команды")
    print("  exit         - выйти из игры")


def show_prices():
    print("Товары и цены:")
    for good in trade_data.GOODS:
        print(f"  {good}: {trade_data.PRICES[good]} кредитов")


# 5: к параметрам добавлены запас топлива и текущая планета.
def show_status(credits, cargo, bought, fuel, planet):
    print(f"Кредиты: {credits}")
    print(f"Топливо корабля: {fuel}")
    print(f"Планета: {planet}")
    # f-строка подставляет выражения в фигурных скобках. sum(values()) считает занятые места.
    print(f"Груз: {sum(cargo.values())} из {trade_data.MAX_CARGO}")
    # Вызываем новый генератор из trade_logic.py и сохраняем возвращённый список.
    goods = cargo_goods(cargo)
    # Пустой список считается False, непустой — True.
    if goods:
        for good in goods:
            print(f"  {good}: {cargo[good]} ед.")
    else:
        print("  Трюм пуст.")
    # Условное выражение: если bought непустое, sorted() создаёт список, join() объединяет его через запятую; иначе — «нет».
    print("Купленные товары:", ", ".join(sorted(bought)) if bought else "нет")


# 5: market использует два генератора — доступных покупок и названий планет.
def show_market(credits, cargo):
    goods = available_purchases(trade_data.PRICES, credits, cargo)
    print("Доступные покупки:")
    for good in goods:
        print(f"  {good}: {trade_data.PRICES[good]} кредитов")
    if not goods:
        print("  Нет доступных покупок.")
    print("Планеты:")
    # Сначала вызывается planet_names(), затем for перебирает возвращённый список.
    for planet in planet_names(trade_data.PLANETS):
        print(f"  {planet}: {trade_data.PLANETS[planet]} ед. топлива")


def main():
    credits = trade_data.START_CREDITS
    cargo = {}
    bought = set()
    fuel = trade_data.START_FUEL
    planet = trade_data.START_PLANET

    # 5: при запуске пытаемся загрузить файл, если он существует.
    try:
        state = load_trader(SAVE_FILE)
    # FileNotFoundError — файл отсутствует; pass ничего не делает, остаются начальные значения.
    except FileNotFoundError:
        pass
    # Кортеж в except позволяет обработать несколько видов исключений; JSONDecodeError относится к ValueError.
    except (OSError, ValueError):
        print("Не удалось загрузить сохранение. Начинаем новую игру.")
    # else после try/except выполняется только при отсутствии исключения в try.
    else:
        credits = state["credits"]
        fuel = state["fuel"]
        cargo = state["cargo"]
        planet = state["planet"]
        # JSON не поддерживает set, поэтому загруженный список превращаем обратно во множество без повторов.
        bought = set(state.get("bought", []))

    print("Добро пожаловать на борт, торговец!")
    print(f"У вас {credits} кредитов. Вместимость трюма — {trade_data.MAX_CARGO} ед.")
    show_help()

    while True:
        # input получает строку, strip убирает пробелы по краям, lower переводит буквы в нижний регистр.
        command = input("> ").strip().lower()

        if command == "exit":
            print("Конец смены. Удачных полётов!")
            break
        elif command == "help":
            show_help()
        elif command == "prices":
            show_prices()
        elif command == "status":
            show_status(credits, cargo, bought, fuel, planet)
        elif command == "market":
            show_market(credits, cargo)
        # 5: собираем текущие переменные в один словарь для записи в JSON.
        elif command == "save":
            state = {
                "credits": credits,
                "fuel": fuel,
                "cargo": cargo,
                "planet": planet,
                # sorted() возвращает отсортированный список, который JSON умеет сохранять.
                "bought": sorted(bought),
            }
            try:
                # Передаём функции два аргумента: путь и словарь состояния.
                save_trader(SAVE_FILE, state)
                print("Игра сохранена.")
            except OSError:
                print("Не удалось сохранить игру.")
        # 5: читаем сохранение; при ошибке текущие игровые переменные не заменяются.
        elif command == "load":
            try:
                state = load_trader(SAVE_FILE)
            except FileNotFoundError:
                print("Файл сохранения не найден.")
            except (OSError, ValueError):
                print("Не удалось загрузить сохранение.")
            # Загрузка прошла успешно: получаем значения словаря по ключам и восстанавливаем переменные.
            else:
                credits = state["credits"]
                fuel = state["fuel"]
                cargo = state["cargo"]
                planet = state["planet"]
                bought = set(state.get("bought", []))
                print("Игра загружена.")
        # 5: startswith() проверяет, начинается ли команда с указанной строки.
        elif command.startswith("fly "):
            # [4:] — срез с индекса 4 до конца (пропускаем «fly »), strip() убирает лишние пробелы.
            target = command[4:].strip()
            if target not in trade_data.PLANETS:
                print("Такой планеты нет. Введите market.")
            elif target == planet:
                print("Вы уже на этой планете.")
            elif fuel < trade_data.PLANETS[target]:
                print("Не хватает топлива.")
            else:
                # По ключу target получаем расход топлива. -= означает fuel = fuel - расход.
                fuel -= trade_data.PLANETS[target]
                planet = target
                print(f"Вы прибыли на планету {planet}.")
        elif command == "expensive":
            goods = expensive_goods(trade_data.PRICES)
            print("Товары дороже 2000:", ", ".join(goods) if goods else "нет")
        elif command.startswith("buy "):
            parts = command.split()
            if len(parts) != 3:
                print("Формат: buy <товар> <количество>")
                continue

            good = parts[1]
            try:
                qty = int(parts[2])
                # Если введено не число, преобразование вызовет ValueError.
            except ValueError:
                print("Количество должно быть числом.")
                continue

            if good not in trade_data.GOODS:
                print("Такого товара нет. Введите prices.")
            elif qty <= 0:
                print("Количество должно быть больше нуля.")
            elif sum(cargo.values()) + qty > trade_data.MAX_CARGO:
                print("В трюме не хватает места.")
            elif trade_data.PRICES[good] * qty > credits:
                print("Не хватает кредитов.")
            elif buy(cargo, good, qty):
                total = trade_data.PRICES[good] * qty
                credits -= total
                add_bought(bought, good)# Запоминаем, что этот товар покупали.
                print(f"Куплено: {good} — {qty} ед. за {total} кредитов.")
        elif command.startswith("sell "):
            parts = command.split()
            if len(parts) != 2:
                print("Формат: sell <товар>")
                continue

            good = parts[1]
            if good not in trade_data.GOODS:
                print("Такого товара нет.")
            elif sell(cargo, good):
                credits += trade_data.PRICES[good]
                print(f"Продана 1 ед. товара «{good}» за {trade_data.PRICES[good]} кредитов.")
            else:
                print("Этого товара нет в трюме.")
        else:
            print("Неизвестная команда. Напишите help.")


# main() запускается при прямом запуске файла, но не при его импорте.
if __name__ == "__main__":
    main()
