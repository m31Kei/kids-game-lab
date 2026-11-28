"""ゲームの「ルール」の部分。画面には何も描かない。

- Entity : マップの上にいるもの（プレイヤー、これから増える敵やアイテムなど）
- World  : いまのゲームの状態。毎フレーム「システム」を順番に動かす
- システム : `def なにか(world, dt, inp)` という形の関数。1つのしくみ = 1つのシステム。
             engine/systems/ に1ファイルずつ置く。デモからは world.add_system(関数) で足す。

arcade を import しないこと（画面なしでテストできるようにするため）。
"""

from __future__ import annotations

import math
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable

from engine.input import InputState
from engine.mapdata import TILE, MapData
from engine.systems.movement import player_movement

DIRECTIONS = ("down", "up", "left", "right")
_EPS = 1e-3


@dataclass(eq=False)
class Entity:
    """マップの上にいるもの。x, y は「足元の中心」（ワールド座標）。"""

    kind: str
    x: float
    y: float
    w: float = 10.0          # 当たり判定の横幅（足元）
    h: float = 6.0           # 当たり判定の高さ（足元）
    sprite: str | None = None   # 見た目の名前（描画側が使う）
    facing: str = "down"
    moving: bool = False
    data: dict[str, Any] = field(default_factory=dict)

    @property
    def left(self) -> float:
        return self.x - self.w / 2

    @property
    def right(self) -> float:
        return self.x + self.w / 2

    @property
    def bottom(self) -> float:
        return self.y - self.h / 2

    @property
    def top(self) -> float:
        return self.y + self.h / 2


System = Callable[["World", float, InputState], None]


@dataclass
class SystemProblem:
    system_name: str
    message: str
    detail: str


class World:
    def __init__(self, map_data: MapData, player_def: Any):
        self.map = map_data
        self.entities: list[Entity] = []
        self.systems: list[System] = [player_movement]
        self.problems: list[SystemProblem] = []
        self.time = 0.0
        start = map_data.points.get("player_start") or (
            map_data.pixel_width / 2,
            map_data.pixel_height / 2,
        )
        self.player: Entity = self.add(
            Entity(
                kind="player",
                x=start[0],
                y=start[1],
                sprite=player_def.sprite,
                data={
                    "name": player_def.name,
                    "speed": player_def.speed,
                    "hp": player_def.hp,
                    "max_hp": player_def.hp,
                },
            )
        )

    # ------------------------------------------------------------ もの
    def add(self, entity: Entity) -> Entity:
        self.entities.append(entity)
        return entity

    def remove(self, entity: Entity) -> None:
        if entity in self.entities:
            self.entities.remove(entity)

    # ------------------------------------------------------------ しくみ
    def add_system(self, system: System) -> System:
        self.systems.append(system)
        return system

    def update(self, dt: float, inp: InputState, safe: bool = False) -> None:
        """1フレーム進める。

        safe=True のときは、エラーを出したシステムだけを止めてゲームを続ける
        （エラーの内容は self.problems に入る）。テストでは safe=False のまま使う。
        """
        self.time += dt
        for system in list(self.systems):
            if not safe:
                system(self, dt, inp)
                continue
            try:
                system(self, dt, inp)
            except Exception as exc:  # noqa: BLE001 - 子どもの改造でゲームを止めないため
                self.systems.remove(system)
                name = getattr(system, "__name__", repr(system))
                self.problems.append(
                    SystemProblem(name, f"{type(exc).__name__}: {exc}", traceback.format_exc())
                )

    # ------------------------------------------------------------ 動き
    def blocked(self, left: float, bottom: float, right: float, top: float) -> bool:
        return self.map.area_blocked(left, bottom, right, top)

    def move(self, e: Entity, dx: float, dy: float) -> tuple[bool, bool]:
        """e を (dx, dy) だけ動かす。壁にぶつかったら壁の手前でぴったり止める。

        戻り値: (横でぶつかったか, 縦でぶつかったか)
        1回に動ける量は 1マス(16px) 未満であること（dt を小さく保つ）。
        """
        hit_x = hit_y = False
        if dx:
            e.x += dx
            if self.blocked(e.left, e.bottom, e.right, e.top):
                hit_x = True
                if dx > 0:
                    e.x = math.floor(e.right / TILE) * TILE - e.w / 2 - _EPS
                else:
                    e.x = (math.floor(e.left / TILE) + 1) * TILE + e.w / 2 + _EPS
        if dy:
            e.y += dy
            if self.blocked(e.left, e.bottom, e.right, e.top):
                hit_y = True
                if dy > 0:
                    e.y = math.floor(e.top / TILE) * TILE - e.h / 2 - _EPS
                else:
                    e.y = (math.floor(e.bottom / TILE) + 1) * TILE + e.h / 2 + _EPS
        return hit_x, hit_y
