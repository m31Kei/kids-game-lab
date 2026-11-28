# 000 歩けるマップ（土台）

状態: 完成

## やりたいこと（言われた言葉そのまま）

> とりあえず、動けるマップと、プロジェクトファイルの中身を作って

## 仕様（Claude が整理）

- Ninja Adventure の素材で、見下ろし型の 40×30 マスのマップ（content/maps/start.tmx）
  - まわりは森、真ん中に土の広場、北に池、東に道と看板、南西に岩場、北東に花畑
- プレイヤー（NinjaGreen）が矢印キー / WASD で歩ける。向きと歩きアニメあり
- walls レイヤーのもの（木の幹・岩・水・看板）とマップの外には入れない
- 木の葉っぱ（above レイヤー）はキャラより手前に描く
- カメラはプレイヤーを追いかけ、マップの外は映さない
- content/player.py と content/settings.py の数字を変えて F5 で反映
- 書きまちがいがあっても止まらず、画面の上に説明を出す

## できたらこうなる（遊んで確かめる方法）

- `uv run main.py` で起動し、矢印キーで歩ける。木や岩や池に入れない
- content/player.py の speed を 160 にして F5 → 速くなる

## 決まっていないこと

- なし

## デモの記録

- 最初の土台なので、デモなしで作った

## 実装メモ

- 触ったファイル: engine/ 全体、content/settings.py, content/player.py, content/maps/
- テスト: tests/test_world.py, tests/test_maps.py, tests/test_content.py
- 残っていること: 効果音・BGM の素材はまだ入れていない（容量が大きいため）
