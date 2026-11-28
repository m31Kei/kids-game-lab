@echo off
chcp 65001 > nul
rem Windows 用: ダブルクリックでゲームを起動します
cd /d "%~dp0"

where uv > nul 2>&1
if errorlevel 1 (
  echo uv が見つかりません。README.md の「はじめかた」を見て、uv を入れてください。
  pause
  exit /b 1
)

uv run main.py
if errorlevel 1 (
  echo.
  echo エラーで止まりました。上のメッセージを大人に見せてね。
  pause
)
