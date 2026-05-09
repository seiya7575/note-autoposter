# note 自動投稿システム

Groq AI で記事を自動生成 → Playwright で note.com に自動投稿するシステムです。

## 必要なもの

- Python 3.10以上
- note.com アカウント
- Groq API キー（無料）

## セットアップ

```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# .envを編集して自分の情報を入力
```

## Groq API キーの取得

1. https://console.groq.com にアクセス
2. 無料登録 → API Keys → Create API Key
3. `.env` の `GROQ_API_KEY` に貼り付け

## 使い方

```bash
# 1記事生成・投稿
python3 main.py

# Mac miniで毎日自動実行する場合（launchd）
# com.note.autoposter.plist を編集してパスを自分の環境に合わせる
# cp com.note.autoposter.plist ~/Library/LaunchAgents/
# launchctl load ~/Library/LaunchAgents/com.note.autoposter.plist
```

## topics.json のカスタマイズ

`topics.json` に投稿したいトピックを追加してください。スクリプトが毎回ランダムに1つ選んで記事を生成します。

## ライセンス

MIT
