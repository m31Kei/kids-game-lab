# マップの作り方（Tiled）

マップは無料のマップエディタ **Tiled**（https://www.mapeditor.org/ ）で描きます。

## ひらき方

1. Tiled をインストールする
2. Tiled で `content/maps/start.tmx` を開く
3. 右の「レイヤー」で描きたいレイヤーを選び、下の「タイルセット」からタイルを選んで、マップに置く
4. 保存（Mac: ⌘S / Windows: Ctrl+S）して、ゲームの画面で **F5**

## レイヤーの役割

| レイヤー | 置くもの | 通れる？ |
|---|---|---|
| ground | 地面（草・土・道） | 通れる |
| decor | 花・草むら | 通れる |
| walls | 木の幹・岩・水・看板 | **通れない** |
| above | 木の葉っぱなど、キャラより手前に見せたいもの | 通れる |
| objects | 名前つきの点。`player_start` がスタート地点 | — |

## きまり

- タイルの大きさは 16×16。新しいマップを作るときは start.tmx をコピーすると楽。
- 「無限マップ (Infinite)」はオフのまま。
- レイヤーの名前は変えない（名前で役割が決まっている）。
- 直したら `uv run pytest` でチェックできる（スタート地点が壁の上にないか、など）。

## タイルセット

| ファイル | 中身 |
|---|---|
| tilesets/floor.tsx | 草・土・道 |
| tilesets/nature.tsx | 木・岩・花・草 |
| tilesets/water.tsx | 水・池 |
| tilesets/element.tsx | 看板・たる・家具など |

ほかのタイルセットは `assets/ninja-adventure/Backgrounds/Tilesets/` にあります。
Tiled の「新しいタイルセット」で追加できます（タイルは 16×16、保存先は tilesets/）。
