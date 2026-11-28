"""プレイヤー（自分が動かすキャラ）。

★ 数字や名前を変えて、F5 を押すとすぐ反映されるよ。
"""

from engine.content import Player

Player(
    name="ニンジャ",
    sprite="NinjaGreen",   # 見た目。assets/ninja-adventure/Actor/Character/ の中のフォルダ名
    speed=80,              # 速さ。1秒に進むピクセル数（16で1マス）
    hp=6,                  # 体力
)
