import json

import pytest
from storage import load_trader, save_trader


# parametrize запускает одну функцию для каждого из трёх словарей state.
@pytest.mark.parametrize("state", [
    {"credits": 1000, "fuel": 100, "cargo": {}, "planet": "земля", "bought": []},
    {"credits": 730, "fuel": 80, "cargo": {"руда": 3}, "planet": "марс", "bought": ["руда"]},
    {"credits": 0, "fuel": 0, "cargo": {"топливо": 2, "кристаллы": 1}, "planet": "венера"},
])
# tmp_path — фикстура pytest, создающая отдельную временную папку для каждого теста.
def test_save_load(tmp_path, state):
    # У объекта Path оператор / соединяет части пути, а не делит числа.
    path = tmp_path / "trader.json"
    save_trader(path, state)
    # assert проверяет, что после записи и чтения словарь совпал с исходным.
    assert load_trader(path) == state


def test_invalid_json(tmp_path):
    path = tmp_path / "trader.json"
    # write_text() записывает заведомо неправильный JSON во временный файл.
    path.write_text("{broken", encoding="utf-8")
    # Тест пройдёт, если внутри with возникнет именно ожидаемое исключение.
    with pytest.raises(json.JSONDecodeError):
        load_trader(path)


def test_missing_file(tmp_path):
    # Файл не создавали: проверяем ошибку при чтении отсутствующего файла.
    with pytest.raises(FileNotFoundError):
        load_trader(tmp_path / "trader.json")


def test_missing_fields(tmp_path):
    path = tmp_path / "trader.json"
    # JSON синтаксически правильный, но не содержит всех обязательных ключей.
    path.write_text('{"credits": 100}', encoding="utf-8")
    # Проверяем, что load_trader отклоняет неполное сохранение.
    with pytest.raises(ValueError):
        load_trader(path)
