"""プロジェクト内のフォルダの場所をまとめたもの。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content"
MAPS_DIR = CONTENT_DIR / "maps"
DEMOS_DIR = ROOT / "demos"
SCREENSHOTS_DIR = ROOT / "screenshots"

ASSETS_DIR = ROOT / "assets"
NINJA_DIR = ASSETS_DIR / "ninja-adventure"
CHARACTERS_DIR = NINJA_DIR / "Actor" / "Character"


def character_sheet(name: str) -> Path:
    """キャラクター名（例: "NinjaGreen"）から画像ファイルの場所を返す。"""
    return CHARACTERS_DIR / name / "SpriteSheet.png"


def available_characters() -> list[str]:
    """使えるキャラクター名の一覧。"""
    return sorted(p.parent.name for p in CHARACTERS_DIR.glob("*/SpriteSheet.png"))
