"""画面の上にかぶせる文字（操作説明、お知らせ、問題の表示）。"""

from __future__ import annotations

import arcade

FONT = (
    "Hiragino Sans", "Hiragino Kaku Gothic ProN",   # Mac
    "Yu Gothic UI", "Yu Gothic", "Meiryo",          # Windows
    "Noto Sans CJK JP", "Noto Sans JP",             # Linux など
    "Arial",
)
HELP_TEXT = "移動: 矢印キー / WASD    F5: 読み直し    Esc: 終了"
MAX_PROBLEMS = 6


class Hud:
    def __init__(self, window: arcade.Window):
        self.window = window
        self.help = arcade.Text(HELP_TEXT, 10, 10, (255, 255, 255, 200), 11, font_name=FONT)
        self.flash_text = arcade.Text("", 0, 0, arcade.color.WHITE, 14, font_name=FONT,
                                      anchor_x="center", bold=True)
        self.flash_left = 0.0
        self.problem_texts: list[arcade.Text] = []
        self.problem_lines: list[str] = []
        self.title_text: arcade.Text | None = None

    def set_title(self, text: str | None) -> None:
        """デモ中など、画面の左上に出しておく見出し。"""
        self.title_text = arcade.Text(text, 10, self.window.height - 24, arcade.color.YELLOW, 13,
                                      font_name=FONT, bold=True) if text else None

    def flash(self, text: str, seconds: float = 2.5) -> None:
        """画面の真ん中あたりに、少しのあいだお知らせを出す。"""
        self.flash_text.text = text
        self.flash_left = seconds

    def set_problems(self, lines: list[str]) -> None:
        self.problem_lines = list(lines)
        shown = lines[:MAX_PROBLEMS]
        if len(lines) > MAX_PROBLEMS:
            shown.append(f"…ほかに {len(lines) - MAX_PROBLEMS} 件")
        top = self.window.height - (40 if self.title_text else 12)
        self.problem_texts = [
            arcade.Text("⚠ " + line, 14, top - 20 * (i + 1), (255, 230, 120), 12, font_name=FONT,
                        width=self.window.width - 28, multiline=False)
            for i, line in enumerate(shown)
        ]

    def update(self, dt: float) -> None:
        self.flash_left = max(0.0, self.flash_left - dt)

    def draw(self) -> None:
        w, h = self.window.width, self.window.height
        arcade.draw_lrbt_rectangle_filled(0, w, 0, 30, (0, 0, 0, 120))
        self.help.draw()
        if self.title_text:
            arcade.draw_lrbt_rectangle_filled(0, w, h - 32, h, (0, 0, 0, 150))
            self.title_text.draw()
        if self.problem_texts:
            bottom = self.problem_texts[-1].y - 10
            top = self.problem_texts[0].y + 22
            arcade.draw_lrbt_rectangle_filled(6, w - 6, bottom, top, (90, 20, 20, 210))
            for t in self.problem_texts:
                t.draw()
        if self.flash_left > 0:
            self.flash_text.position = (w / 2, 60)
            tw = self.flash_text.content_width
            arcade.draw_lrbt_rectangle_filled(w / 2 - tw / 2 - 12, w / 2 + tw / 2 + 12, 50, 82, (0, 0, 0, 170))
            self.flash_text.draw()
