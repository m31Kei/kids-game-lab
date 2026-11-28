"""content/maps/ のマップのテスト。Tiled でマップを直したら、これで壊れていないか確かめられる。"""

from pathlib import Path

import pytest
import pytiled_parser

from engine import paths
from engine.mapdata import MapData

ALL_MAPS = sorted(paths.MAPS_DIR.glob("*.tmx"))


@pytest.mark.parametrize("map_path", ALL_MAPS, ids=lambda p: p.name)
def test_map_loads_and_player_can_stand_at_start(map_path: Path):
    m = MapData.from_tiled(map_path)
    assert "player_start" in m.points, "objects レイヤーに player_start という点を置いてね"
    x, y = m.points["player_start"]
    assert not m.area_blocked(x - 5, y - 3, x + 5, y + 3), "player_start が壁の上にあります"


@pytest.mark.parametrize("map_path", ALL_MAPS, ids=lambda p: p.name)
def test_tileset_images_exist(map_path: Path):
    tmap = pytiled_parser.parse_map(map_path)
    for tileset in tmap.tilesets.values():
        assert tileset.image is not None and Path(tileset.image).exists(), f"画像がありません: {tileset.image}"


def test_start_map_is_closed_by_walls():
    m = MapData.from_tiled(paths.MAPS_DIR / "start.tmx")
    for col in range(m.width):
        assert m.solid[0][col] and m.solid[m.height - 1][col]
    for row in range(m.height):
        assert m.solid[row][0] and m.solid[row][m.width - 1]
