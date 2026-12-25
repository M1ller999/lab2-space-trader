import json
from models import Ship


class Storage:
    def __init__(self, path="trader.json"):
        self._path = path

    def save(self, state):
        Ship.from_state(state)  # проверяем данные до записи
        # with закрывает файл автоматически; w — запись с перезаписью содержимого.
        with open(self._path, "w", encoding="utf-8") as file:
            # dump записывает данные в файл; ensure_ascii=False оставляет русский текст, indent задаёт отступы.
            json.dump(state, file, ensure_ascii=False, indent=4)

    def load(self):
        # r — чтение, utf-8 задаёт кодировку текста.
        with open(self._path, "r", encoding="utf-8") as file:
            # load читает JSON и преобразует его в обычные объекты Python.
            state = json.load(file)
        Ship.from_state(state)
        return state
