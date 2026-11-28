# My Game — みんなで育てる2Dアクション

「こんな機能がほしい！」を、Claude Code といっしょに足していく、見下ろし型の2Dアクションゲームの土台です。
いまは **歩けるマップ** だけ。剣も敵も宝箱も、これからみんなで足していきます。

![](docs/screenshot.png)

## はじめかた

### 1回だけやること（大人）

ゲームを動かすのに **uv**（Python を自動で用意してくれる道具）を使います。

- Mac: ターミナルで `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: PowerShell で `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

（くわしくは https://docs.astral.sh/uv/ ）

### 遊ぶ

- Mac: `はじめる.command` をダブルクリック
- Windows: `はじめる.bat` をダブルクリック
- ターミナルから: `uv run main.py`

初回だけ、必要なものをダウンロードするので少し時間がかかります。

### 操作

| キー | 動き |
|---|---|
| 矢印キー / WASD | 歩く |
| F5 | 読み直し（content/ やマップを変えたら押す） |
| Esc | 終わる |

## 自分でいじってみる

- **お題カード** → [お題/README.md](お題/README.md)（上から順にやると、ゲームがどんどんできていく）
- **プレイヤーの速さや見た目** → `content/player.py` の数字や名前を変えて F5
- **マップ** → 無料の [Tiled](https://www.mapeditor.org/) で `content/maps/start.tmx` を開いて描く（[描き方](content/maps/README.md)）

## Claude Code といっしょに機能を足す

新しい機能は、いきなり作らずに **小さなデモで確かめてから** 本物に入れます。

| 順番 | Claude に言うこと | 何が起きる |
|---|---|---|
| 1 | `/idea ハンマーで岩を壊したい` | Claude が設計メモ（docs/features/）を書き、決まっていないことを質問してくる |
| 2 | `/demo` | 小さなお試し版（demos/）ができる。遊んでみて「OK」か「ここがダメ」を言う |
| 3 | `/build` | OK が出たら、本物のゲームに入れてテストまでしてくれる |

ルールの全体は [CLAUDE.md](CLAUDE.md) にあります。

## フォルダ

| フォルダ | 中身 |
|---|---|
| `content/` | みんながいじる場所（プレイヤー、設定、マップ。これから武器や敵も） |
| `engine/` | ゲームの土台（ふだんは触らない） |
| `demos/` | お試し版（使い捨て） |
| `docs/` | 設計図。大筋（00〜02）と、機能ごとの小筋（features/） |
| `お題/` | お題カード |
| `tests/` | 自動テスト（`uv run pytest`） |
| `assets/` | 絵の素材と、そのクレジット |

## 素材

絵は [Ninja Adventure - Asset Pack](https://pixel-boy.itch.io/ninja-adventure-asset-pack)（作: Pixel-boy, AAA / CC0）を使っています。
素材を足すときのルールは [assets/CREDITS.md](assets/CREDITS.md) を見てください。
