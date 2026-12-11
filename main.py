# Лабораторная работа 4, вариант 77
# Симулятор космической торговли

import trade_data
from trade_logic import buy, sell, add_bought, expensive_goods


def show_help():
    print("Команды:")
    print("  prices       - показать товары и цены")
    print("  buy <товар> <кол-во> - купить товар")
    print("  sell <товар> - продать одну единицу товара")
    print("  status       - показать кредиты и груз")
    print("  expensive    - товары дороже 2000 кредитов")
    print("  help         - показать команды")
    print("  exit         - выйти из игры")


def show_prices():
    print("Товары и цены:")
    for good in trade_data.GOODS:
        print(f"  {good}: {trade_data.PRICES[good]} кредитов")


def show_status(credits, cargo, bought):
    print(f"Кредиты: {credits}")
    print(f"Гр{sum(cargo.values())}уз:  из {trade_data.MAX_CARGO}")
    if cargo:
        for good, qty in cargo.items():
            print(f"  {good}: {qty} ед.")
    else:
        print("  Трюм пуст.")
    print("Купленные товары:", ", ".join(sorted(bought)) if bought else "нет")


def main():
    credits = trade_data.START_CREDITS
    cargo = {}
    bought = set()

    print("Добро пожаловать на борт, торговец!")
    print(f"У вас {credits} кредитов. Вместимость трюма — {trade_data.MAX_CARGO} ед.")
    show_help()

    while True:
        command = input("> ").strip().lower()

        if command == "exit":
            print("Конец смены. Удачных полётов!")
            break
        elif command == "help":
            show_help()
        elif command == "prices":
            show_prices()
        elif command == "status":
            show_status(credits, cargo, bought)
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


if __name__ == "__main__":
    main()
