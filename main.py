#!/usr/bin/env python3
"""note.com 毎日1記事 下書き自動生成スクリプト"""
import json, os, random, sys
from groq import Groq
from post_to_note import post_draft_to_note

# ── 設定 ──
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
TOPICS_FILE = os.path.join(BASE_DIR, 'topics.json')
POSTED_FILE = os.path.join(BASE_DIR, 'posted.json')

NOTE_EMAIL    = os.environ.get('NOTE_EMAIL', '')
NOTE_PASSWORD = os.environ.get('NOTE_PASSWORD', '')
GROQ_API_KEY  = os.environ.get('GROQ_API_KEY', '')

# SNSスクールへのCTA（LINE URLを設定してください）
LINE_URL = os.environ.get('NOTE_LINE_URL', 'https://lin.ee/XXXXXXX')

CTA_BLOCK = f"""

---

## まとめ・行動ステップ

今回の内容を実践することで、SNSを使った副業の第一歩を踏み出せます。

「でも、何から始めていいかわからない…」という方は、私のSNSスクールで一緒に学びましょう。0から副業で収入を得るまでの全ステップを伝えています。

👇 まずは無料のLINEに登録してみてください

{LINE_URL}

登録者限定で、副業でSNSを使って最初の1万円を稼ぐロードマップをプレゼントしています。
"""


# ── トピック管理 ──
def load_posted() -> list:
    if os.path.exists(POSTED_FILE):
        with open(POSTED_FILE, encoding='utf-8') as f:
            return json.load(f)
    return []


def save_posted(posted: list) -> None:
    with open(POSTED_FILE, 'w', encoding='utf-8') as f:
        json.dump(posted, f, ensure_ascii=False, indent=2)


def pick_topic(posted_keywords: list) -> dict:
    with open(TOPICS_FILE, encoding='utf-8') as f:
        topics = json.load(f)
    remaining = [t for t in topics if t['keyword'] not in posted_keywords]
    if not remaining:
        # 全キーワードを使い切ったらリセット
        print('[note] 全キーワード使用済。リセットして最初から。')
        remaining = topics
    return random.choice(remaining)


# ── 記事生成 ──
def generate_article(topic: dict) -> tuple[str, str]:
    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""あなたは副業・SNSマーケティングの専門家として、note.comに投稿する記事を書いてください。

【キーワード】{topic['keyword']}
【カテゴリ】{topic.get('category', '副業・SNS')}
【ターゲット読者】副業や在宅ワークに興味がある20〜40代の会社員・主婦
【目的】有益な情報を提供し、読者がSNSを使った副業に興味を持つようにする

【記事の要件】
- 文字数：2500〜3500文字
- note.comのMarkdown形式（# ## ### 見出し、**太字**、箇条書き使用）
- 冒頭：読者の悩みに共感する導入（1〜2段落）
- 中盤：具体的な方法・手順を3〜5項目で解説（数字・事例を含める）
- 終盤：「まとめ」見出しで要点整理
- CTAは書かない（後で追加する）
- 口調：丁寧・親しみやすい（ですます調）
- 営業感を出さず情報提供メインにする

出力フォーマット：
TITLE: （記事タイトル）
---
（本文をここから）
"""

    response = client.chat.completions.create(
        model='llama-3.3-70b-versatile',
        max_tokens=5000,
        messages=[{'role': 'user', 'content': prompt}],
    )

    raw = response.choices[0].message.content.strip()

    # タイトルと本文を分割
    title = ''
    body_lines = []
    in_body = False

    for line in raw.split('\n'):
        if line.startswith('TITLE:') and not title:
            title = line.replace('TITLE:', '').strip()
        elif line == '---' and title and not in_body:
            in_body = True
        elif in_body:
            body_lines.append(line)

    if not title:
        # フォールバック：最初の行をタイトルに
        title = raw.split('\n')[0].replace('#', '').strip()
        body_lines = raw.split('\n')[1:]

    body = '\n'.join(body_lines).strip() + CTA_BLOCK
    return title, body


# ── メイン ──
def main():
    if not NOTE_EMAIL or not NOTE_PASSWORD:
        print('[note] ❌ NOTE_EMAIL / NOTE_PASSWORD が未設定です', file=sys.stderr)
        sys.exit(1)
    if not GROQ_API_KEY:
        print('[note] ❌ GROQ_API_KEY が未設定です', file=sys.stderr)
        sys.exit(1)

    posted = load_posted()
    topic = pick_topic(posted)
    print(f'[note] 今日のトピック: 「{topic["keyword"]}」')

    print('[note] 記事生成中...')
    title, body = generate_article(topic)
    print(f'[note] 生成完了: 「{title}」（{len(body)}文字）')

    success = post_draft_to_note(NOTE_EMAIL, NOTE_PASSWORD, title, body)

    if success:
        posted.append(topic['keyword'])
        save_posted(posted)
        print(f'[note] ✅ 完了: 「{title}」を下書き保存しました')
    else:
        print(f'[note] ❌ 投稿失敗。/tmp/note-*.png を確認してください', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
