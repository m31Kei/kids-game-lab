"""content/ のファイルで使う「部品」と、それを読み込むしくみ。

content/ の .py ファイルの中で部品を作ると（例: `Player(speed=80)`）、
それだけで自動的に登録される。engine 側のコードを書きかえる必要はない。

新しい種類の部品（武器、敵、ブロック…）を足すときは:
  1. このファイルに @dataclass を追加し、__post_init__ で _register(self) を呼ぶ
  2. LoadedContent に取り出し口を足す
  3. docs/01_architecture.md の「部品の一覧」を更新する

読み込みでエラーが出ても、ゲームは止めずに「問題リスト」に入れて画面に表示する。
"""

from __future__ import annotations

import runpy
import traceback
from dataclasses import dataclass, field
from pathlib import Path

from engine import paths

# 読み込み中の登録先（load_content の間だけ入っている）
_current: list | None = None


def _register(obj) -> None:
    if _current is not None:
        _current.append(obj)


# ====================================================================== 部品


@dataclass
class Settings:
    """ゲーム全体の設定。content/settings.py で使う。"""

    title: str = "My Game"
    start_map: str = "start.tmx"   # content/maps/ の中のファイル名
    zoom: float = 3.0              # 画面の拡大率（大きいほどアップになる）
    window_width: int = 960
    window_height: int = 640

    def __post_init__(self):
        _register(self)


@dataclass
class Player:
    """プレイヤー。content/player.py で使う。"""

    name: str = "プレイヤー"
    sprite: str = "NinjaGreen"   # assets/ninja-adventure/Actor/Character/ の中のフォルダ名
    speed: float = 80.0          # 1秒に進むピクセル数（16で1マス）
    hp: int = 6

    def __post_init__(self):
        _register(self)


# ====================================================================== 読み込み


@dataclass
class ContentProblem:
    file: str          # どのファイルか
    message: str       # 人が読むための説明
    detail: str = ""   # くわしい情報（Claude が直すとき用）


@dataclass
class LoadedContent:
    settings: Settings
    player: Player
    problems: list[ContentProblem] = field(default_factory=list)
    all_items: list = field(default_factory=list)

    def of_type(self, kind: type) -> list:
        return [x for x in self.all_items if isinstance(x, kind)]


def load_content(content_dir: Path | None = None) -> LoadedContent:
    """content/ の中の .py ファイルを全部読み、部品を集める。"""
    global _current
    content_dir = content_dir or paths.CONTENT_DIR
    items: list = []
    problems: list[ContentProblem] = []

    files = sorted(
        p for p in content_dir.rglob("*.py")
        if not p.name.startswith("_") and "__pycache__" not in p.parts
    )
    for path in files:
        rel = _relative(path)
        _current = []
        try:
            runpy.run_path(str(path), run_name=f"content_{path.stem}")
            items.extend(_current)
        except Exception as exc:  # noqa: BLE001 - 1つのファイルの失敗でゲームを止めない
            problems.append(ContentProblem(rel, friendly_message(exc, path), traceback.format_exc()))
        finally:
            _current = None

    settings = _last(items, Settings) or Settings()
    player = _last(items, Player) or Player()
    problems += _check_player(player)
    problems += _check_settings(settings, content_dir)
    return LoadedContent(settings=settings, player=player, problems=problems, all_items=items)


def _last(items: list, kind: type):
    found = [x for x in items if isinstance(x, kind)]
    return found[-1] if found else None


def _check_player(player: Player) -> list[ContentProblem]:
    problems = []
    if not paths.character_sheet(player.sprite).exists():
        problems.append(ContentProblem(
            "content/player.py",
            f"キャラ「{player.sprite}」が見つからないので NinjaGreen にしました。"
            " assets/ninja-adventure/Actor/Character/ の中のフォルダ名を書いてね",
        ))
        player.sprite = "NinjaGreen"
    if not isinstance(player.speed, (int, float)) or player.speed <= 0:
        problems.append(ContentProblem("content/player.py", "speed は 0 より大きい数にしてね（80 にしました）"))
        player.speed = 80.0
    return problems


def _check_settings(settings: Settings, content_dir: Path) -> list[ContentProblem]:
    problems = []
    if not (content_dir / "maps" / settings.start_map).exists():
        problems.append(ContentProblem(
            "content/settings.py",
            f"マップ「{settings.start_map}」が content/maps/ に見つからないので start.tmx にしました",
        ))
        settings.start_map = "start.tmx"
    if not isinstance(settings.zoom, (int, float)) or settings.zoom <= 0:
        problems.append(ContentProblem("content/settings.py", "zoom は 0 より大きい数にしてね（3 にしました）"))
        settings.zoom = 3.0
    return problems


def friendly_message(exc: BaseException, path: Path) -> str:
    """エラーを、子どもにも読める説明に言いかえる。"""
    line = _error_line(exc, path)
    where = f"{path.name} の {line} 行目" if line else path.name
    if isinstance(exc, SyntaxError):
        return f"{where}: 書き方にまちがいがあります（カッコやカンマ、クォートを確認してね）"
    if isinstance(exc, NameError):
        return f"{where}: 「{getattr(exc, 'name', '?')}」という名前が見つかりません（つづりを確認してね）"
    if isinstance(exc, TypeError) and "unexpected keyword argument" in str(exc):
        bad = str(exc).split("'")[-2] if "'" in str(exc) else "?"
        return f"{where}: 「{bad}」という項目はありません（つづりを確認してね）"
    return f"{where}: {type(exc).__name__}: {exc}"


def _error_line(exc: BaseException, path: Path) -> int | None:
    if isinstance(exc, SyntaxError):
        return exc.lineno
    tb = exc.__traceback__
    line = None
    while tb is not None:
        if Path(tb.tb_frame.f_code.co_filename).resolve() == path.resolve():
            line = tb.tb_lineno
        tb = tb.tb_next
    return line


def _relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(paths.ROOT).as_posix()
    except ValueError:
        return str(path)
