import json
import pytest
from models import Ship
from storage import Storage


# Один тест сохранения и загрузки запускается для разных словарей состояния.
@pytest.mark.parametrize("state", [
    {"credits": 1000, "fuel": 100, "cargo": {}, "planet": "земля", "bought": []},
    {"credits": 730, "fuel": 80, "cargo": {"руда": 3}, "planet": "марс", "bought": ["руда"]},
    {"credits": 0, "fuel": 0, "cargo": {"топливо": 2, "кристаллы": 1}, "planet": "венера"},
])
def test_save_load(tmp_path, state):
    # tmp_path — временная папка от pytest; / соединяет части пути.
    storage = Storage(tmp_path / "trader.json")
    storage.save(state)
    assert storage.load() == state


def test_invalid_json(tmp_path):
    path = tmp_path / "trader.json"
    path.write_text("{broken", encoding="utf-8")
    # Проверяем именно ошибку разбора некорректного JSON.
    with pytest.raises(json.JSONDecodeError):
        Storage(path).load()


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        Storage(tmp_path / "trader.json").load()


def test_missing_fields(tmp_path):
    path = tmp_path / "trader.json"
    path.write_text('{"credits": 100}', encoding="utf-8")
    with pytest.raises(ValueError):
        Storage(path).load()


@pytest.mark.parametrize("key, value", [
    ("credits", -1),
    ("fuel", -1),
    ("cargo", {"руда": -1}),
    ("cargo", {"руда": 11}),
    ("cargo", {"алмазы": 1}),
    ("planet", "сатурн"),
    ("bought", "руда"),
    ("cargo", None),
])
def test_invalid_state(tmp_path, key, value):
    path = tmp_path / "trader.json"
    state = Ship().to_state()
    state[key] = value
    # dumps возвращает строку JSON, а write_text записывает её в файл.
    path.write_text(json.dumps(state), encoding="utf-8")
    with pytest.raises(ValueError):
        Storage(path).load()


def test_invalid_save_preserves_previous_file(tmp_path):
    storage = Storage(tmp_path / "trader.json")
    state = Ship().to_state()
    storage.save(state)
    with pytest.raises(ValueError):
        # ** распаковывает словарь в новый словарь, затем credits заменяется на -1.
        storage.save({**state, "credits": -1})
    assert storage.load() == state
