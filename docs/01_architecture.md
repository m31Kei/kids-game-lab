# 01 設計（大筋）

> engine/ を変えたら、この文書も一緒に更新する。

## 全体の形

```
          ┌──────────── ルール（arcade を使わない・テストできる）────────────┐
キー入力 → │ input.py → World.update(dt, inp) → systems/* が順に動く → Entity が変わる │
          └───────────────────────────────────────────────────────────────┘
                                         ↓ 毎フレーム
          ┌──────────── 見た目（arcade を使う）────────────┐
          │ render.py が Entity と Tiled マップを描く / hud.py が文字を描く │
          └──────────────────────────────────────────────┘
content/*.py（部品）と content/maps/*.tmx（マップ）は起動時と F5 で読み直す
```

| ファイル | 役割 | arcade |
|---|---|---|
| engine/world.py | `Entity`（マップ上のもの）と `World`（状態・システムの実行・壁との当たり） | 使わない |
| engine/mapdata.py | マップから「通れないマス」と「名前つきの点」を読む | 使わない |
| engine/input.py | `InputState`（動作名で入力を表す） | 使わない |
| engine/content.py | content/ で使う部品の定義と、読み込み・エラーの言いかえ | 使わない |
| engine/systems/ | しくみ（システム）。1つのしくみ = 1ファイル | 使わない |
| engine/render.py | マップとキャラを描く。カメラ。アニメーション | 使う |
| engine/hud.py | 操作説明・お知らせ・問題の表示 | 使う |
| engine/app.py | ウィンドウ、キー割り当て（KEYMAP）、起動オプション、デモの読み込み | 使う |

## 座標と大きさ

- 単位はピクセル。**マップの左下が (0, 0)、x は右、y は上が +**（Tiled は上から数えるので mapdata.py で変換している）。
- 1マス = 16px（`engine.mapdata.TILE`）。表示は `Settings.zoom` 倍（いまは3倍）。
- `Entity.x, y` は **足元の中心**。当たり判定は足元の小さな四角（`w`×`h`、プレイヤーは 10×6）。
  絵は足元から `SPRITE_OFFSET_Y`(4px) 上に中心がくるように描く（render.py）。

## しくみ（システム）

- 形: `def なまえ(world: World, dt: float, inp: InputState) -> None`
- 置き場所: `engine/systems/なまえ.py`。最初から動かすものは `World.__init__` の `self.systems` に入れる。
- いまあるもの: `movement.player_movement`（矢印キーで動く、ななめでも同じ速さ、壁でぴったり止まる）
- 壁との当たりは `world.move(entity, dx, dy)` を使う（横→縦の順に動かし、ぶつかったら壁の手前で止める。1回の移動は16px未満）。
- アプリでは `world.update(..., safe=True)` で動かすので、エラーを出したシステムだけが止まり、画面に表示される。

## 部品（content）

content/ の .py ファイルの中で部品を作ると、それだけで登録される（`__post_init__` で `_register(self)`）。

| 部品 | 使う場所 | 項目 |
|---|---|---|
| `Settings` | content/settings.py | title, start_map, zoom, window_width, window_height |
| `Player` | content/player.py | name, sprite（キャラのフォルダ名）, speed（px/秒）, hp |

新しい種類を足すとき:
1. engine/content.py に `@dataclass` を足し、`__post_init__` で `_register(self)`。
2. まちがいやすい項目はチェックして `ContentProblem` を返し、ふつうの値で続ける（`_check_player` を参考に）。
3. 使う側は `LoadedContent.of_type(部品の型)` で取り出す。
4. 見本を1つ content/ に置き、この表を更新する。

読み込みのエラー（書きまちがい・知らない項目名など）は `friendly_message()` で子どもにも読める文にして、画面の上に出す。

## マップ（Tiled）

- 置き場所: `content/maps/*.tmx`。タイルセットは `content/maps/tilesets/*.tsx`（画像は assets/ninja-adventure/）。
- タイルは 16×16。**無限マップ(Infinite)はオフ。**
- レイヤー（名前で役割が決まる。上から描かれる順は下の表の上から）:

| レイヤー | 種類 | 役割 |
|---|---|---|
| ground | タイル | 地面（草・土・道） |
| decor | タイル | かざり（花・草むら）。通れる |
| walls | タイル | **何か置いたマスは通れない**（木の幹・岩・水・看板） |
| above | タイル | キャラより手前に描く（木の葉っぱなど）。通れる |
| objects | オブジェクト | 名前つきの点。`player_start` = スタート地点 |

- 描く順番: ground → decor → walls → (world_drawers) → 影 → キャラ（下にいるものほど手前） → above

## デモ

- `demos/NNN-slug/demo.py` に `TITLE`, `MAP`（任意）, `setup(game)` を書く。`uv run main.py --demo NNN` で動く。
- `setup(game)` で使えるもの（game は app.py の `GameWindow`）:
  - `game.world` … World（`world.add(Entity(...))`, `world.player`, `world.map` など）
  - `game.add_system(fn)` … しくみを足す
  - `game.add_drawer(fn, where="world" | "screen")` … 自分で描く（arcade の描画関数を使ってよい）
  - `game.show_message(text)` … お知らせを出す
- デモは engine/ と content/ を書きかえない。F5 でデモごと読み直せる。

## テストと確認

- `uv run pytest` … tests/ のテスト。ルール（world）・マップ（全 .tmx）・content の読み込み。
- `--keys` と `--screenshot` で、画面の動きを自動で確かめられる（app.py の `KeyScript`）。
