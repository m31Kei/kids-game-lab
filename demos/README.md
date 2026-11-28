# demos/ — お試し版（使い捨て）

新しい機能は、いきなり本番に入れずに、まずここで **いちばん小さいデモ** を作って遊んでみます。
OK が出たら、本番用に作り直します（`/build`）。デモそのものは使い捨てです。

## 動かし方

```bash
uv run main.py --demo 004      # demos/004-*/ が動く。F5 でデモごと読み直し
```

## 作り方（Claude は `/demo` でこの手順をやる）

1. `_template/` をコピーして `NNN-slug/` にする（NNN は docs/features/ の番号）
2. `demo.py` の `TITLE` と `setup(game)` を書く
3. engine/ と content/ は書きかえない。必要なものは全部このフォルダの中へ

`setup(game)` で使えるものは docs/01_architecture.md の「デモ」を見てください。
