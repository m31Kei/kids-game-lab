"""ルール（engine/world.py）のテスト。画面は出さない。"""

import math

from engine.content import Player
from engine.input import keys
from engine.mapdata import TILE, MapData
from engine.systems.movement import choose_facing
from engine.world import World

ROOM = [
    "#######",
    "#.....#",
    "#..P..#",
    "#.....#",
    "#######",
]


def make_world(rows=ROOM, speed=80):
    return World(MapData.from_ascii(rows), Player(speed=speed))


def run(world, inp, seconds, dt=1 / 60):
    for _ in range(round(seconds / dt)):
        world.update(dt, inp)


def test_player_starts_at_P():
    w = make_world()
    assert (w.player.x, w.player.y) == (3 * TILE + 8, 2 * TILE + 8)


def test_moves_at_its_speed():
    w = make_world(speed=60)
    x0 = w.player.x
    run(w, keys("right"), 0.25)
    assert math.isclose(w.player.x - x0, 15, abs_tol=0.5)


def test_stops_exactly_at_walls():
    for direction in ("right", "left", "up", "down"):
        w = make_world()
        run(w, keys(direction), 3)
        p = w.player
        if direction == "right":
            assert 6 * TILE - 0.1 < p.right <= 6 * TILE
        if direction == "left":
            assert TILE <= p.left < TILE + 0.1
        if direction == "up":
            assert 4 * TILE - 0.1 < p.top <= 4 * TILE
        if direction == "down":
            assert TILE <= p.bottom < TILE + 0.1


def test_diagonal_is_not_faster():
    w = make_world(speed=60)
    x0, y0 = w.player.x, w.player.y
    run(w, keys("right", "up"), 0.2)
    assert math.isclose(math.hypot(w.player.x - x0, w.player.y - y0), 12, abs_tol=0.5)


def test_cannot_leave_the_map_even_without_walls():
    w = make_world(["...", ".P.", "..."])
    run(w, keys("left", "down"), 3)
    assert w.player.left >= 0 and w.player.bottom >= 0


def test_facing_and_walking_flag():
    w = make_world()
    run(w, keys("left"), 0.1)
    assert w.player.facing == "left" and w.player.moving
    run(w, keys(), 0.1)
    assert not w.player.moving


def test_choose_facing_keeps_current_direction_on_diagonals():
    assert choose_facing("down", 1, 0) == "right"
    assert choose_facing("right", 1, 1) == "right"
    assert choose_facing("left", 1, 1) == "up"


def test_broken_system_is_stopped_in_safe_mode():
    w = make_world()

    def broken(world, dt, inp):
        raise ValueError("oops")

    w.add_system(broken)
    w.update(1 / 60, keys(), safe=True)
    assert broken not in w.systems
    assert "oops" in w.problems[0].message
    w.update(1 / 60, keys("right"), safe=True)  # 他のしくみは動き続ける
    assert w.player.moving
