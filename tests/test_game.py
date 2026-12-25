from game import Game
from storage import Storage


def test_game_commands(tmp_path, monkeypatch, capsys):
    path = tmp_path / "trader.json"
    # iter создаёт итератор, next выдаёт очередную команду.
    commands = iter([
        "buy руда 3", "fly марс", "save", "ship fast",
        "fly венера", "status", "load", "status", "exit",
    ])
    # Подменяем input: lambda — короткая функция, возвращающая следующую команду.
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))
    Game(path).run()
    # capsys перехватывает вывод print, out содержит текст из консоли.
    output = capsys.readouterr().out
    assert "Время полёта: 2 ч." in output
    assert "Время полёта: 1 ч." in output
    assert "Топливо корабля: 20" in output
    assert "Топливо корабля: 80" in output
    assert "Корабль: Быстрый корабль" in output
    assert Storage(path).load() == {
        "credits": 730, "fuel": 80, "cargo": {"руда": 3},
        "planet": "марс", "bought": ["руда"],
    }


def test_invalid_commands(tmp_path, monkeypatch, capsys):
    commands = iter(["buy руда abc", "buy золото 1", "fly сатурн",
                     "sell руда", "ship x", "load", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))
    Game(tmp_path / "trader.json").run()
    output = capsys.readouterr().out
    assert "Количество должно быть числом." in output
    assert "Не хватает кредитов." in output
    assert "Такой планеты нет." in output
    assert "Этого товара нет в трюме." in output
    assert "Формат: ship normal или ship fast" in output
    assert "Файл сохранения не найден." in output
