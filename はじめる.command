#!/bin/bash
# Mac 用: ダブルクリックでゲームを起動します
cd "$(dirname "$0")" || exit 1

if ! command -v uv >/dev/null 2>&1; then
  echo "uv が見つかりません。README.md の「はじめかた」を見て、uv を入れてください。"
  read -r -p "Enter キーで閉じます"
  exit 1
fi

uv run main.py
status=$?
if [ $status -ne 0 ]; then
  echo ""
  echo "エラーで止まりました。上のメッセージを大人に見せてね。"
  read -r -p "Enter キーで閉じます"
fi
