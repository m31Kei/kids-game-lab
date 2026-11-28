"""見た目（描画）の担当。ルールは engine/world.py にあり、ここは「見せる」だけ。

描く順番（下から）:
    ground → decor → walls → [ワールド用の追加描画] → 影 → キャラ（y で並べかえ） → above
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import arcade
from arcade.camera import Camera2D

from engine import paths
from engine.world import DIRECTIONS, Entity, World

LAYERS_BELOW = ("ground", "decor", "walls")
LAYERS_ABOVE = ("above",)
WALK_FPS = 8            # 歩きアニメの速さ（1秒あたりのコマ数）
SPRITE_OFFSET_Y = 4     # 足元(当たり判定の中心)から、絵の中心までの高さ
SHADOW_OFFSET_Y = -2


class CharacterLook:
    """Ninja Adventure のキャラ画像 (SpriteSheet.png)。

    列 = 向き（下・上・左・右）、行0〜3 = 歩きのコマ。
    """

    def __init__(self, name: str):
        sheet = arcade.load_spritesheet(paths.character_sheet(name))
        self.textures = sheet.get_texture_grid(size=(16, 16), columns=4, count=28)

    def frame(self, facing: str, step: int) -> arcade.Texture:
        d = DIRECTIONS.index(facing) if facing in DIRECTIONS else 0
        return self.textures[(step % 4) * 4 + d]


class Renderer:
    def __init__(self, window: arcade.Window, world: World, map_path: Path, zoom: float):
        self.window = window
        self.world = world
        self.zoom = zoom
        self.tile_map = arcade.load_tilemap(map_path, scaling=1.0)
        lists = self.tile_map.sprite_lists
        self.below = [lists[n] for n in LAYERS_BELOW if n in lists]
        self.above = [lists[n] for n in LAYERS_ABOVE if n in lists]
        self.camera = Camera2D(zoom=zoom)
        self.screen_camera = Camera2D()
        self.shadows = arcade.SpriteList()
        self.actors = arcade.SpriteList()
        self._shadow_texture = arcade.load_texture(paths.CHARACTERS_DIR / "Shadow.png")
        self._looks: dict[str, CharacterLook] = {}
        self._sprites: dict[Entity, tuple[arcade.Sprite, arcade.Sprite, dict]] = {}
        # デモや新しい機能が、自分で何かを描きたいとき用
        self.world_drawers: list[Callable[[], None]] = []
        self.screen_drawers: list[Callable[[], None]] = []

    # ------------------------------------------------------------ 見た目の準備
    def look(self, name: str) -> CharacterLook:
        if name not in self._looks:
            self._looks[name] = CharacterLook(name)
        return self._looks[name]

    def snap(self, v: float) -> float:
        """画面のピクセルにぴったり合わせる（ドット絵がにじまないように）。"""
        return round(v * self.zoom) / self.zoom

    # ------------------------------------------------------------ 毎フレーム
    def update(self, dt: float) -> None:
        alive = set()
        for e in self.world.entities:
            if not e.sprite:
                continue
            alive.add(e)
            if e not in self._sprites:
                sprite, shadow = arcade.Sprite(), arcade.Sprite(self._shadow_texture)
                self.actors.append(sprite)
                self.shadows.append(shadow)
                self._sprites[e] = (sprite, shadow, {"t": 0.0})
            sprite, shadow, state = self._sprites[e]
            state["t"] = state["t"] + dt if e.moving else 0.0
            step = int(state["t"] * WALK_FPS) if e.moving else 0
            sprite.texture = self.look(e.sprite).frame(e.facing, step)
            sprite.position = (self.snap(e.x), self.snap(e.y + SPRITE_OFFSET_Y))
            shadow.position = (self.snap(e.x), self.snap(e.y + SHADOW_OFFSET_Y))
        for e in [e for e in self._sprites if e not in alive]:
            sprite, shadow, _ = self._sprites.pop(e)
            sprite.remove_from_sprite_lists()
            shadow.remove_from_sprite_lists()
        # 画面の下にいるものほど手前に描く
        self.actors.sort(key=lambda s: -s.center_y)

    def camera_target(self) -> tuple[float, float]:
        """プレイヤーを追いかける。マップの外は映さない。"""
        view_w = self.window.width / self.zoom
        view_h = self.window.height / self.zoom
        map_w, map_h = self.world.map.pixel_width, self.world.map.pixel_height
        p = self.world.player
        x, y = (p.x, p.y) if p in self.world.entities else (map_w / 2, map_h / 2)
        x = min(max(x, view_w / 2), map_w - view_w / 2) if map_w > view_w else map_w / 2
        y = min(max(y, view_h / 2), map_h - view_h / 2) if map_h > view_h else map_h / 2
        return self.snap(x), self.snap(y)

    def draw(self) -> None:
        self.camera.position = self.camera_target()
        with self.camera.activate():
            for layer in self.below:
                layer.draw(pixelated=True)
            for fn in self.world_drawers:
                fn()
            self.shadows.draw(pixelated=True)
            self.actors.draw(pixelated=True)
            for layer in self.above:
                layer.draw(pixelated=True)
        with self.screen_camera.activate():
            for fn in self.screen_drawers:
                fn()
