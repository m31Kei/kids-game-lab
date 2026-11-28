"""入力（キーボードなど）を「動作の名前」に変えたもの。

ゲームのルール側は「どのキーか」は気にせず、"up" や "attack" といった
動作の名前だけを見る。キーの割り当ては engine/app.py の KEYMAP にある。
"""

from dataclasses import dataclass

ACTIONS = ("up", "down", "left", "right", "attack", "use")


@dataclass(frozen=True)
class InputState:
    held: frozenset[str] = frozenset()      # いま押されている動作
    pressed: frozenset[str] = frozenset()   # このフレームで押し始めた動作

    @property
    def move_x(self) -> float:
        return float(("right" in self.held) - ("left" in self.held))

    @property
    def move_y(self) -> float:
        """上が +1（画面の上向き）。"""
        return float(("up" in self.held) - ("down" in self.held))

    def is_held(self, action: str) -> bool:
        return action in self.held

    def was_pressed(self, action: str) -> bool:
        return action in self.pressed


def keys(*actions: str) -> InputState:
    """テストやデモ用: InputState を手早く作る。 keys("right", "up")"""
    return InputState(held=frozenset(actions))
