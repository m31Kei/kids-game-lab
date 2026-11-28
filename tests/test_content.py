"""content/ の読み込みのテスト。まちがえても止まらず、わかりやすく教えてくれるか。"""

from pathlib import Path

from engine.app import KeyScript
from engine.content import Player, load_content


def make_content(tmp_path: Path, files: dict[str, str]) -> Path:
    (tmp_path / "maps").mkdir()
    (tmp_path / "maps" / "start.tmx").write_text("")
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def test_project_content_has_no_problems():
    content = load_content()
    assert content.problems == [], [p.message for p in content.problems]
    assert isinstance(content.player, Player)


def test_typo_in_a_field_name_is_explained(tmp_path):
    d = make_content(tmp_path, {"player.py": "from engine.content import Player\nPlayer(sped=3)\n"})
    content = load_content(d)
    assert any("sped" in p.message and "2 行目" in p.message for p in content.problems)
    assert content.player.speed == 80  # ふつうの値で続ける


def test_syntax_error_is_explained(tmp_path):
    d = make_content(tmp_path, {"player.py": "from engine.content import Player\nPlayer(speed=80\n"})
    content = load_content(d)
    assert any("書き方" in p.message for p in content.problems)


def test_unknown_character_falls_back(tmp_path):
    d = make_content(tmp_path, {"player.py": "from engine.content import Player\nPlayer(sprite='Nope')\n"})
    content = load_content(d)
    assert content.player.sprite == "NinjaGreen"
    assert any("Nope" in p.message for p in content.problems)


def test_key_script_parsing():
    script = KeyScript.parse("right:0.5, up+left:0.25, wait:0.25")
    assert [(sorted(a), s) for a, s in script.steps] == [(["right"], 0.5), (["left", "up"], 0.25), ([], 0.25)]
    assert script.held(0.1) == {"right"}
