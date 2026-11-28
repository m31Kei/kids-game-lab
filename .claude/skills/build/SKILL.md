---
name: build
description: 承認（OK）されたデモを、設計（docs/01_architecture.md）に沿って content/ と engine/ に本実装し、テストを足して通し、設計図と一覧を更新する。小筋の状態が「承認」のときだけ使う。
---

# /build — 承認されたデモを本番に入れる

入力: 番号（例: `/build 004`）（$ARGUMENTS）。

## 前提の確認

- 小筋の状態が「承認」でなければ、ここで止まる。「まだ承認されていないので、先に `/demo NNN` でデモを見てもらいましょう」と伝える。

## 手順

1. 小筋・`demos/NNN-slug/`・`docs/01_architecture.md`・`docs/02_rules.md` を読む。
2. git が使えれば、作業ブランチ `feature/NNN-slug` を作る（すでにあればそれを使う）。
3. **作り方を3〜5行で先に伝える**（足すファイル・変えるファイル）。engine/ を変えるときは理由も書く。
   engine の大きな作り変えになるときは、ここで確認を取ってから進む。
4. 実装する。
   - **デモのコードをコピペしない。** 設計に沿って作り直す。
   - 1つのもの = 1ファイルで content/ に置く。新しい種類の部品は engine/content.py に dataclass を足し、
     まちがいやすい項目はチェックして ContentProblem を返す。**見本を1つ** content/ に入れる。
   - 新しいしくみは `engine/systems/なまえ.py` に `def なまえ(world, dt, inp)` として書き、World に登録する。
   - ルールの部分（world / mapdata / input / content / systems）は arcade を import しない。見た目は render.py / hud.py。
   - content/ のファイルは短く、名前は英語、コメントは日本語（子どもが読んで数字を変えられるように）。
5. テストを足す（例: ハンマーで岩はこわれる、鉄はこわれない）。`uv run pytest` を全部通す。
   テストを消したり弱めたりして通さない。
6. 本番の画面でも確かめる: `uv run main.py --keys "..." --screenshot screenshots/build-NNN.png --frames 10` を撮って Read で見る。
7. 記録する。
   - 小筋: 状態を「完成」にし、「実装メモ」（触ったファイル・テスト・残っていること）を書く。
   - `docs/features/README.md` の表を更新する。
   - 設計が変わったら `docs/01_architecture.md`、新しい数字やルールが増えたら `docs/02_rules.md` を更新する。
   - `お題/` に関係するカードがあれば反映し、次にできそうなお題を1つ提案する。
8. `demos/NNN-slug/` を消してよいか聞き、OK なら消す。
9. 最後に、遊び方（どのキーで何ができるか）を短く伝え、コミットするかを聞く（勝手にコミット・プッシュしない）。
