"""マップから「ルールに必要な情報」だけを取り出す。

- どのマスが通れないか（walls レイヤーに何か置いてあるマス）
- 名前つきの点（objects レイヤーの player_start など）

見た目（描画）は engine/render.py の担当。このファイルは arcade を使わないので、
画面を出さずにテストできる。

座標のきまり（ワールド座標）:
    単位はピクセル。マップの左下が (0, 0)。x は右、y は「上」が +。
    Tiled のマップは上から数えるので、読み込むときに変換している。
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

TILE = 16               # 1マスのピクセル数
SOLID_LAYER = "walls"   # このレイヤーに置いたタイルは通れない
OBJECT_LAYER = "objects"
_EDGE = 1e-6            # ちょうど境目に触れているだけなら重なっていないことにする


class MapError(Exception):
    """マップの形式に問題があるとき。"""


@dataclass
class MapData:
    width: int                      # 横のマス数
    height: int                     # 縦のマス数
    solid: list[list[bool]]         # solid[row][col]。row=0 が一番上
    points: dict[str, tuple[float, float]] = field(default_factory=dict)
    path: Path | None = None

    @property
    def pixel_width(self) -> int:
        return self.width * TILE

    @property
    def pixel_height(self) -> int:
        return self.height * TILE

    def tile_at(self, x: float, y: float) -> tuple[int, int]:
        """ワールド座標 → (col, row)。row は上から数える。"""
        return math.floor(x / TILE), self.height - 1 - math.floor(y / TILE)

    def is_solid_tile(self, col: int, row: int) -> bool:
        if col < 0 or row < 0 or col >= self.width or row >= self.height:
            return True  # マップの外は通れない
        return self.solid[row][col]

    def area_blocked(self, left: float, bottom: float, right: float, top: float) -> bool:
        """四角い範囲が、通れないマスに少しでも重なっていれば True。"""
        c0, r_bottom = self.tile_at(left, bottom)
        c1, r_top = self.tile_at(right - _EDGE, top - _EDGE)
        for row in range(r_top, r_bottom + 1):
            for col in range(c0, c1 + 1):
                if self.is_solid_tile(col, row):
                    return True
        return False

    # ------------------------------------------------------------------ 作り方

    @classmethod
    def from_tiled(cls, path: str | Path) -> MapData:
        """Tiled のマップファイル (.tmx / .tmj) を読む。"""
        import pytiled_parser as tp

        path = Path(path)
        if not path.exists():
            raise MapError(f"マップファイルが見つかりません: {path}")
        tmap = tp.parse_map(path)
        if tmap.infinite:
            raise MapError(f"{path.name}: Tiled の「無限マップ(Infinite)」はオフにしてください")
        if (tmap.tile_size.width, tmap.tile_size.height) != (TILE, TILE):
            raise MapError(f"{path.name}: タイルの大きさは {TILE}x{TILE} にしてください")

        w, h = tmap.map_size.width, tmap.map_size.height
        solid = [[False] * w for _ in range(h)]
        points: dict[str, tuple[float, float]] = {}
        found_walls = False

        for layer in _all_layers(tmap.layers):
            if isinstance(layer, tp.TileLayer) and layer.name == SOLID_LAYER:
                found_walls = True
                for r, row in enumerate(layer.data or []):
                    for c, gid in enumerate(row):
                        if gid:
                            solid[r][c] = True
            elif isinstance(layer, tp.ObjectLayer) and layer.name == OBJECT_LAYER:
                for obj in layer.tiled_objects:
                    if not obj.name:
                        continue
                    x, y_down = obj.coordinates.x, obj.coordinates.y
                    if isinstance(obj, tp.tiled_object.Rectangle):
                        x += obj.size.width / 2
                        y_down += obj.size.height / 2
                    points[obj.name] = (x, h * TILE - y_down)

        if not found_walls:
            raise MapError(f"{path.name}: 「{SOLID_LAYER}」という名前のタイルレイヤーがありません")
        return cls(w, h, solid, points, path)

    @classmethod
    def from_ascii(cls, rows: list[str]) -> MapData:
        """テスト用の小さなマップを文字で作る。

        '#' = 通れない, '.' = 通れる, 'P' = player_start（そのマスの中心）
        """
        h, w = len(rows), len(rows[0])
        solid = [[ch == "#" for ch in row] for row in rows]
        points: dict[str, tuple[float, float]] = {}
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == "P":
                    points["player_start"] = (c * TILE + TILE / 2, (h - 1 - r) * TILE + TILE / 2)
        return cls(w, h, solid, points)


def _all_layers(layers):
    """グループの中のレイヤーも含めて、全部のレイヤーを順に返す。"""
    import pytiled_parser as tp

    for layer in layers:
        if isinstance(layer, tp.LayerGroup):
            yield from _all_layers(layer.layers or [])
        else:
            yield layer
