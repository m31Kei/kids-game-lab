"""デモのひな形。新しいデモはこのフォルダをコピーして demos/NNN-なまえ/ を作る。

    uv run main.py --demo NNN        （F5 でデモごと読み直せる）

デモのきまり:
  - その機能が「どう見えて、どう動くか」を確かめるためだけの、いちばん小さい版にする
  - engine/ と content/ は書きかえない。必要なものは全部このフォルダの中に書く
  - 使い捨てでいい（OK が出たら、本番用にきちんと作り直す）
"""

TITLE = "ひな形: Z キーでメッセージが出るだけ"
MAP = None   # 専用のマップを使うときは "map.tmx" など（このフォルダに置く）


def setup(game):
    """デモが始まるときに1回だけ呼ばれる。game は engine/app.py の GameWindow。"""

    def show_message_on_attack(world, dt, inp):
        # 毎フレーム呼ばれる「しくみ（システム）」
        if inp.was_pressed("attack"):
            game.show_message("Z キーが押されたよ！")

    game.add_system(show_message_on_attack)
