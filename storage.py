# Стандартный модуль Python для чтения и записи JSON; устанавливать отдельно не нужно.
import json


# path — путь к файлу, state — словарь с состоянием игры.
def save_trader(path, state):
    # w — запись (создаёт или перезаписывает файл). with закрывает файл автоматически.
    with open(path, "w", encoding="utf-8") as file:
        # dump записывает данные в файл; ensure_ascii=False сохраняет русские буквы, indent=4 задаёт отступы.
        json.dump(state, file, ensure_ascii=False, indent=4)


# Читаем сохранение и возвращаем данные, если они прошли проверки.
def load_trader(path):
    # r — чтение. as file связывает открытый файловый объект с именем file.
    with open(path, "r", encoding="utf-8") as file:
        # load преобразует JSON из файла в объект Python; битый JSON вызовет JSONDecodeError.
        state = json.load(file)

    # isinstance проверяет тип объекта. not меняет True на False и наоборот.
    if not isinstance(state, dict):
        # raise вызывает исключение, которое можно перехватить через except в main.py.
        raise ValueError("Неверный формат сохранения")
    # all() возвращает True, если каждый ключ есть в словаре; выражение for выдаёт результаты проверок.
    if not all(key in state for key in ("credits", "fuel", "cargo", "planet")):
        raise ValueError("В сохранении отсутствуют данные")
    # type() проверяет точный тип; is not int исключает даже True/False. or — достаточно одного нарушения.
    if type(state["credits"]) is not int or type(state["fuel"]) is not int:
        raise ValueError("Неверные кредиты или топливо")
    # Проверяем допустимость значений, а не только их тип.
    if state["credits"] < 0 or state["fuel"] < 0:
        raise ValueError("Кредиты и топливо не могут быть отрицательными")
    # dict — словарь, str — строка; если хотя бы один тип неверный, вызываем ошибку.
    if not isinstance(state["cargo"], dict) or not isinstance(state["planet"], str):
        raise ValueError("Неверный трюм или планета")
    # any() возвращает True, если хотя бы одно количество имеет неверный тип или отрицательное значение.
    if any(type(qty) is not int or qty < 0 for qty in state["cargo"].values()):
        raise ValueError("Неверное количество товара")
    # get() возвращает пустой список, если необязательного ключа bought нет.
    bought = state.get("bought", [])
    # Проверяем, что bought — список и все его элементы — строки. or не проверяет правую часть, если левая истинна.
    if not isinstance(bought, list) or not all(isinstance(good, str) for good in bought):
        raise ValueError("Неверный список покупок")
    # Возвращаем словарь в main.py только после успешных проверок.
    return state
