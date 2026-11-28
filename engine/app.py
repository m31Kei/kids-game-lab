"""ウィンドウを開いてゲームを動かす部分と、起動オプション。

    uv run main.py                         # ふつうに遊ぶ
    uv run main.py --demo 001              # demos/001-xxx/ のデモを動かす
    uv run main.py --screenshot screenshots/now.png --keys "right:0.5,up:0.3"
                                           # 自動でキーを押して、画像を保存して終了

デモや新しい機能からは、GameWindow の次のものを使う:
    game.world            ルールの状態（engine/world.py の World）
    game.add_system(fn)   毎フレーム fn(world, dt, inp) を呼んでもらう
    game.add_drawer(fn, where="world" | "screen")  自分で何かを描く
    game.show_message(text)  画面にお知らせを出す
"""

from __future__ import annotations

import argparse
import runpy
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import arcade

from engine import paths
from engine.content import LoadedContent, load_content
from engine.hud import Hud
from engine.input import InputState
from engine.mapdata import MapData
from engine.render import Renderer
from engine.world import System, World

KEYMAP = {
    arcade.key.UP: "up", arcade.key.W: "up",
    arcade.key.DOWN: "down", arcade.key.S: "down",
    arcade.key.LEFT: "left", arcade.key.A: "left",
    arcade.key.RIGHT: "right", arcade.key.D: "right",
    arcade.key.Z: "attack", arcade.key.J: "attack", arcade.key.SPACE: "attack",
    arcade.key.X: "use", arcade.key.K: "use",
}
MAX_DT = 0.05   # 1フレームで進める時間の上限（壁抜けを防ぐ）


@dataclass
class KeyScript:
    """--keys "right:0.5,up+left:0.3" を順番に再生する。"""

    steps: list[tuple[frozenset[str], float]] = field(default_factory=list)
    t: float = 0.0

    @classmethod
    def parse(cls, text: str | None) -> KeyScript:
        steps = []
        for part in (text or "").split(","):
            part = part.strip()
            if not part:
                continue
            names, _, seconds = part.partition(":")
            actions = frozenset(n.strip() for n in names.split("+") if n.strip() and n.strip() != "wait")
            steps.append((actions, float(seconds or 0.5)))
        return cls(steps)

    @property
    def done(self) -> bool:
        return self.t >= sum(s for _, s in self.steps)

    def held(self, dt: float) -> frozenset[str]:
        start = 0.0
        current: frozenset[str] = frozenset()
        for actions, seconds in self.steps:
            if start <= self.t < start + seconds:
                current = actions
                break
            start += seconds
        self.t += dt
        return current


class GameWindow(arcade.Window):
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.content: LoadedContent = load_content()
        s = self.content.settings
        super().__init__(s.window_width, s.window_height, s.title, vsync=True)
        self.background_color = (20, 24, 32)
        self.held: set[str] = set()
        self.pressed: set[str] = set()
        self.frame = 0
        self.script = KeyScript.parse(args.keys)
        self._last_scripted: frozenset[str] = frozenset()
        self.demo_dir = find_demo(args.demo) if args.demo else None
        self.setup()

    # ------------------------------------------------------------ 準備
    def setup(self) -> None:
        problems = [p.message for p in self.content.problems]
        demo_module: dict = {}
        if self.demo_dir:
            try:
                demo_module = runpy.run_path(str(self.demo_dir / "demo.py"), run_name="demo")
            except Exception as exc:  # noqa: BLE001
                problems.append(f"デモの読み込みでエラー: {type(exc).__name__}: {exc}")
                traceback.print_exc()

        map_path = self.choose_map(demo_module)
        try:
            map_data = MapData.from_tiled(map_path)
        except Exception as exc:  # noqa: BLE001
            problems.append(f"マップ {map_path.name} を読めませんでした: {exc}")
            map_path = paths.MAPS_DIR / "start.tmx"
            map_data = MapData.from_tiled(map_path)

        self.world = World(map_data, self.content.player)
        zoom = self.args.zoom or self.content.settings.zoom
        self.renderer = Renderer(self, self.world, map_path, zoom)
        self.hud = Hud(self)
        if self.demo_dir:
            self.hud.set_title(f"デモ: {self.demo_dir.name}   {demo_module.get('TITLE', '')}")
            setup_fn = demo_module.get("setup")
            if callable(setup_fn):
                try:
                    setup_fn(self)
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"デモの setup でエラー: {type(exc).__name__}: {exc}")
                    traceback.print_exc()
        self.hud.set_problems(problems)
        for p in self.content.problems:
            if p.detail:
                print(f"[content problem] {p.file}\n{p.detail}")

    def choose_map(self, demo_module: dict) -> Path:
        if self.args.map:
            return resolve_map(self.args.map)
        if self.demo_dir and demo_module.get("MAP"):
            return self.demo_dir / demo_module["MAP"]
        return paths.MAPS_DIR / self.content.settings.start_map

    def reload(self) -> None:
        """F5: content/ とマップ（とデモ）を読み直す。"""
        self.content = load_content()
        self.setup()
        self.hud.flash("読み直しました")

    # ------------------------------------------------------------ デモ・機能から使うもの
    def add_system(self, fn: System) -> System:
        return self.world.add_system(fn)

    def add_drawer(self, fn: Callable[[], None], where: str = "world") -> None:
        target = self.renderer.screen_drawers if where == "screen" else self.renderer.world_drawers
        target.append(fn)

    def show_message(self, text: str, seconds: float = 2.5) -> None:
        self.hud.flash(text, seconds)

    # ------------------------------------------------------------ 毎フレーム
    def on_update(self, delta_time: float) -> None:
        dt = min(delta_time, MAX_DT)
        scripted = self.script.held(dt)
        held = frozenset(self.held) | scripted
        pressed = frozenset(self.pressed) | (scripted - self._last_scripted)
        self._last_scripted = scripted
        inp = InputState(held=held, pressed=pressed)
        self.pressed.clear()
        before = len(self.world.problems)
        self.world.update(dt, inp, safe=True)
        if len(self.world.problems) > before:
            for prob in self.world.problems[before:]:
                print(f"[system problem] {prob.system_name}\n{prob.detail}")
            self.hud.set_problems(self.hud.problem_lines + [
                f"しくみ「{p.system_name}」でエラーが出たので止めました: {p.message}"
                for p in self.world.problems[before:]
            ])
        self.renderer.update(dt)
        self.hud.update(dt)
        self.frame += 1

    def on_draw(self) -> None:
        self.clear()
        self.renderer.draw()
        self.hud.draw()
        if self.args.screenshot and self.script.done and self.frame >= self.args.frames:
            out = Path(self.args.screenshot)
            out.parent.mkdir(parents=True, exist_ok=True)
            arcade.get_image().save(out)
            print(f"screenshot saved: {out}")
            self.close()

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            self.close()
            return
        if symbol == arcade.key.F5:
            self.reload()
            return
        action = KEYMAP.get(symbol)
        if action:
            self.held.add(action)
            self.pressed.add(action)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        action = KEYMAP.get(symbol)
        if action:
            self.held.discard(action)


# ---------------------------------------------------------------- 起動まわり


def resolve_map(name: str) -> Path:
    p = Path(name)
    if p.exists():
        return p
    return paths.MAPS_DIR / name


def find_demo(name: str) -> Path:
    """'001' や '001-sword' から demos/ のフォルダを探す。"""
    exact = paths.DEMOS_DIR / name
    if (exact / "demo.py").exists():
        return exact
    matches = sorted(d for d in paths.DEMOS_DIR.glob(f"{name}*") if (d / "demo.py").exists())
    if not matches:
        raise SystemExit(f"デモ「{name}」が demos/ に見つかりません")
    return matches[0]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="ゲームを起動します")
    parser.add_argument("--map", help="遊ぶマップ（例: start.tmx）")
    parser.add_argument("--demo", help="動かすデモ（例: 001 または 001-sword）")
    parser.add_argument("--screenshot", help="画像を保存して終了する（例: screenshots/now.png）")
    parser.add_argument("--frames", type=int, default=20, help="スクリーンショットまでのフレーム数")
    parser.add_argument("--keys", help='自動で押すキー（例: "right:0.5,up+left:0.3,wait:0.2"）')
    parser.add_argument("--zoom", type=float, help="拡大率を一時的に変える（1 にするとマップ全体が見える）")
    args = parser.parse_args(argv)
    GameWindow(args)
    arcade.run()
