#!/bin/bash
# note.com 下書き自動投稿スクリプト

DIR="$(cd "$(dirname "$0")" && pwd)"
LOG="$DIR/note-autoposter.log"
ENV_FILE="$DIR/.env"

# .env 読み込み
if [ -f "$ENV_FILE" ]; then
    export $(grep -v '^#' "$ENV_FILE" | xargs)
fi

echo "========================================" >> "$LOG"
echo "$(date '+%Y-%m-%d %H:%M:%S') 開始" >> "$LOG"

cd "$DIR"
python3 main.py >> "$LOG" 2>&1
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') ✅ 成功" >> "$LOG"
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') ❌ 失敗 (exit: $EXIT_CODE)" >> "$LOG"
fi

echo "========================================" >> "$LOG"
