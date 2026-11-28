"""しくみ: 矢印キーでプレイヤーを動かす。"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from engine.input import InputState

if TYPE_CHECKING:
    from engine.world import World


def player_movement(world: World, dt: float, inp: InputState) -> None:
    """押している方向へ動かす。ななめでも速さは同じ。壁では止まる。"""
    p = world.player
    if p not in world.entities:
        return
    mx, my = inp.move_x, inp.move_y
    length = math.hypot(mx, my)
    if length > 1:
        mx, my = mx / length, my / length
    speed = p.data.get("speed", 80)
    world.move(p, mx * speed * dt, my * speed * dt)
    p.moving = length > 0
    if p.moving:
        p.facing = choose_facing(p.facing, mx, my)


def choose_facing(current: str, mx: float, my: float) -> str:
    """押している方向から、向く方向を決める。ななめのときは今の向きをなるべく保つ。"""
    wanted = set()
    if mx > 0:
        wanted.add("right")
    if mx < 0:
        wanted.add("left")
    if my > 0:
        wanted.add("up")
    if my < 0:
        wanted.add("down")
    if current in wanted:
        return current
    if my > 0:
        return "up"
    if my < 0:
        return "down"
    return "right" if mx > 0 else "left"
