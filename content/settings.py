"""ゲーム全体の設定。"""

from engine.content import Settings

Settings(
    title="My Game",
    start_map="start.tmx",   # 最初に遊ぶマップ（content/maps/ の中）
    zoom=3,                  # 画面の拡大率。大きくするとアップになる
)
