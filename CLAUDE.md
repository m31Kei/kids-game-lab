# CLAUDE.md

このリポジトリは、小学校高学年の子どもたちが「こんな機能がほしい」と言ったものを、
Claude Code と一緒に足していく **2D見下ろしアクションゲームの土台** です（Python + Arcade）。
Claude を操作するのは大人。子どもはアイデアを出し、デモを遊んで OK / ダメ を決めます。

## いちばん大事なルール: 新しい機能は「要望 → デモ → 承認 → 本実装」

| 段階 | コマンド | やること |
|---|---|---|
| 要望 | `/idea` | 言われた言葉をそのまま小筋 `docs/features/NNN-slug.md` に書き、仕様を整理。決まっていないことは **最大3つ** 質問する |
| デモ | `/demo` | `demos/NNN-slug/demo.py` に **いちばん小さいデモ** を作る。自分でスクショを撮って確認してから見せ、「このデモでOKですか？」と聞く |
| 承認 | — | **OK が出るまで本実装に進まない。** ダメと言われたら言われたところだけ直して、もう一度見せる |
| 本実装 | `/build` | 承認されたデモを、設計（docs/01_architecture.md）に沿って content/ と engine/ に作り直す。テストを足して `uv run pytest` を通す |

- デモでは engine/ と content/ を書きかえない（デモのフォルダの中だけで完結させる）。デモは使い捨て。
- デモを省略してよいのは: 数値・文字・素材の差し替え / 原因がはっきりしたバグ修正 / ドキュメントの修正。迷ったらデモを作る。
- 勝手に仕様を決めない。決まっていないことは小筋の「決まっていないこと」に書いて聞く。
- 1つの小筋 = 1つの機能。大きすぎる要望は小さく分けることを提案する。

## コマンド

```bash
uv run main.py                      # 遊ぶ（F5 で content/ とマップを読み直し）
uv run main.py --demo 004           # demos/004-*/ のデモを動かす
uv run pytest                       # テスト（ルール・マップ・content のチェック）

# 確認用: 自動でキーを押し、画像を保存して終了する（ウィンドウが一瞬開く）
uv run main.py --keys "right:0.5,up+left:0.3,attack:0.1,wait:0.3" --screenshot screenshots/now.png --frames 10
uv run main.py --zoom 1.5 --screenshot screenshots/map.png    # マップ全体を見る
```

- 保存した画像は Read で見て、思った通りか自分で確かめる（Retina だと2倍の大きさになる）。
- `--keys` の動作名: up / down / left / right / attack(Z) / use(X) / wait。`+` で同時押し、`:秒`。
- mise を使っているPCでは、プロジェクトの mise.toml で uv が有効になる（それでも動かなければ `mise exec uv@0.13.7 -- uv ...`）。

## フォルダと設計の要点（くわしくは docs/01_architecture.md）

```
engine/        土台。ふつうは触らない。変えたら docs/01_architecture.md も更新する
  world.py       ルールの状態（Entity, World）。arcade を import しない
  mapdata.py     マップの「通れる/通れない」と名前つきの点。arcade を import しない
  input.py       入力を動作名（up, attack…）にしたもの
  content.py     content/ で使う部品（Settings, Player…）と読み込み
  systems/       しくみ（毎フレーム動く関数）。1つのしくみ = 1ファイル
  render.py hud.py app.py   描画・画面の文字・起動（ここだけ arcade を使う）
content/       みんなが足す場所。1つのもの = 1ファイル。短く、日本語コメント、名前は英語
  maps/          Tiled のマップ（.tmx）。レイヤー: ground / decor / walls(通れない) / above / objects
demos/         お試し版（使い捨て）。_template/ をコピーして作る
docs/          設計図。00_concept・01_architecture・02_rules が大筋、features/ が小筋（1機能1ファイル）
tests/         自動テスト
お題/          子ども向けのお題カード
assets/        素材（Ninja Adventure, CC0）と CREDITS.md
```

設計のきまり:
- **ルールと見た目を分ける。** world.py / mapdata.py / input.py / content.py / systems/ は arcade を import しない（画面なしでテストできるように）。
- **新しいしくみ** は `engine/systems/なまえ.py` に `def なまえ(world, dt, inp)` として書き、World に登録する。
- **新しい種類の部品**（武器・敵・ブロックなど）は engine/content.py に dataclass を足し、見本を1つ content/ に置く。
- **エラーでゲームを止めない。** content の読み込みエラーや、システムのエラーは画面に表示して続ける（今あるしくみを使う）。
- 座標はピクセル、マップの左下が (0,0)、y は上が +。1マス = 16px。Entity の x, y は足元の中心。

## 話し方

- 日本語で、短く。大人が子どもに読んで伝えられるように、専門用語は避けるか一言で説明する。
- 子どものアイデアを否定しない。難しいときは「まず小さく作る案」を出す。
- 質問は最大3つ、できれば選択肢つきで。

## 素材

- 使う素材は assets/ninja-adventure/（CC0）。キャラは Actor/Character、敵は Actor/Monster、武器は Items/Weapons など。
- 新しい素材を入れたら **assets/CREDITS.md に必ず記録**（出典・作者・ライセンス・日付）。ライセンスが分からないもの、再配布禁止のものは入れない。AI で作ったものは「AI生成（ツール名・日付）」と書く。
- 名前・キャラ・見た目はオリジナルにする（既存のゲームのキャラや固有名詞を使わない）。

## Git

- 1機能 = 1ブランチ（`feature/NNN-slug`）。**コミットやプッシュは、大人に確認してから。**
- テストを消したり弱めたりして通さない。マップ（.tmx）は人が Tiled で直していることがあるので、丸ごと作り直さない。
