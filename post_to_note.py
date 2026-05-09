"""note.com に記事を下書き保存する (Playwright)"""
import asyncio, sys, os
from playwright.async_api import async_playwright


async def _post_draft(email: str, password: str, title: str, body: str) -> bool:
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = await browser.new_context(
            user_agent=(
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/120.0.0.0 Safari/537.36'
            ),
            viewport={'width': 1280, 'height': 800},
        )
        page = await context.new_page()

        try:
            # ── 1. ログイン ──
            print('[note] ログインページへ移動...')
            await page.goto('https://note.com/login', wait_until='domcontentloaded')
            await page.wait_for_timeout(2000)

            # メール入力
            await page.fill('input[name="login_id"]', email)
            await page.wait_for_timeout(500)
            await page.fill('input[name="password"]', password)
            await page.wait_for_timeout(500)
            await page.click('button[type="submit"]')
            await page.wait_for_timeout(4000)

            # ログイン確認
            if 'login' in page.url:
                await page.screenshot(path='/tmp/note-login-fail.png')
                print('[note] ❌ ログイン失敗。スクリーンショット: /tmp/note-login-fail.png')
                return False

            print(f'[note] ✅ ログイン成功')

            # ── 2. 新規記事ページへ ──
            await page.goto('https://note.com/notes/new', wait_until='domcontentloaded')
            await page.wait_for_timeout(4000)
            await page.screenshot(path='/tmp/note-editor.png')
            print('[note] エディタ画面へ移動')

            # ── 3. タイトル入力 ──
            title_selectors = [
                'input[placeholder*="タイトル"]',
                'textarea[placeholder*="タイトル"]',
                '[data-placeholder*="タイトル"]',
                '.p-textNote__title input',
                '.p-textNote__title textarea',
            ]
            title_el = None
            for sel in title_selectors:
                try:
                    title_el = await page.wait_for_selector(sel, timeout=5000)
                    print(f'[note] タイトル欄発見: {sel}')
                    break
                except Exception:
                    continue

            if title_el:
                await title_el.click()
                await page.wait_for_timeout(300)
                # 既存テキストをクリア
                await page.keyboard.press('Control+a')
                await page.keyboard.press('Delete')
                await title_el.type(title, delay=30)
            else:
                print('[note] ⚠️ タイトル欄が見つかりません')
                await page.screenshot(path='/tmp/note-no-title.png')

            await page.wait_for_timeout(500)

            # ── 4. 本文入力 (CDP insertText) ──
            body_selectors = [
                '.ProseMirror',
                '[contenteditable="true"]',
                '.editor-content [contenteditable]',
                '.p-textNote__body [contenteditable]',
            ]
            body_el = None
            for sel in body_selectors:
                try:
                    body_el = await page.wait_for_selector(sel, timeout=5000)
                    print(f'[note] 本文欄発見: {sel}')
                    break
                except Exception:
                    continue

            if body_el:
                await body_el.click()
                await page.wait_for_timeout(500)
                # CDP経由で直接テキスト挿入（日本語・長文に対応）
                cdp = await context.new_cdp_session(page)
                await cdp.send('Input.insertText', {'text': body})
                print('[note] 本文挿入完了')
            else:
                print('[note] ⚠️ 本文欄が見つかりません')
                await page.screenshot(path='/tmp/note-no-body.png')
                return False

            await page.wait_for_timeout(1000)

            # ── 5. 下書き保存 ──
            draft_selectors = [
                'button:has-text("下書きに保存")',
                'button:has-text("下書き保存")',
                'button:has-text("下書き")',
                '[data-type="save-draft"]',
            ]
            saved = False
            for sel in draft_selectors:
                try:
                    btn = await page.wait_for_selector(sel, timeout=5000)
                    await btn.click()
                    saved = True
                    print(f'[note] 下書き保存ボタンクリック: {sel}')
                    break
                except Exception:
                    continue

            await page.wait_for_timeout(3000)
            await page.screenshot(path='/tmp/note-saved.png')

            if saved:
                print('[note] ✅ 下書き保存完了')
                return True
            else:
                print('[note] ⚠️ 下書き保存ボタンが見つかりません')
                return False

        except Exception as e:
            print(f'[note] ❌ エラー: {e}', file=sys.stderr)
            try:
                await page.screenshot(path='/tmp/note-error.png')
            except Exception:
                pass
            return False
        finally:
            await browser.close()


def post_draft_to_note(email: str, password: str, title: str, body: str) -> bool:
    return asyncio.run(_post_draft(email, password, title, body))
