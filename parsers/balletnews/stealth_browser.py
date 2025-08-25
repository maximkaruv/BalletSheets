import asyncio
import json
import os
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import html


class StealthBrowser:
    def __init__(self, headless=True, cookies_file="cookies.json"):
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
        self.cookies_file = cookies_file
        self.playwright = None


    # Запускаем браузер
    async def start(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        self.context = await self.browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
            java_script_enabled=True,
        )

        # Загружаем сохранённые cookies
        if os.path.exists(self.cookies_file):
            try:
                with open(self.cookies_file, "r", encoding="utf-8") as f:
                    cookies = json.load(f)
                await self.context.add_cookies(cookies)
            except Exception as e:
                print(f"[WARN] Не удалось загрузить cookies: {e}")

        # Блокируем ненужные ресурсы
        async def block_resources(route):
            if route.request.resource_type in ["image", "stylesheet", "font"]:
                await route.abort()
            else:
                await route.continue_()
        await self.context.route("**/*", block_resources)

        stealth = Stealth()
        await stealth.apply_stealth_async(self.context)

        self.page = await self.context.new_page()
        await self.page.set_extra_http_headers({
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
        })


    # Получаем чистый html страницы
    async def get_page_content(self, url, timeout_=6000, wait_selector=None):
        await self.page.goto(url, timeout=timeout_, wait_until="networkidle")
        await self.page.wait_for_load_state("networkidle")

        if wait_selector:
            await self.page.wait_for_selector(wait_selector)

        await asyncio.sleep(3)

        # Сохраняем cookies на будущее
        try:
            cookies = await self.context.cookies()
            with open(self.cookies_file, "w", encoding="utf-8") as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[WARN] Не удалось сохранить cookies: {e}")

        page_content = await self.page.content()
        result = html.unescape(page_content)

        with open('fetch/last_fetch.html', 'w', encoding='utf-8') as f:
            f.write(result)

        return result


    # Закрываем браузер
    async def close(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
