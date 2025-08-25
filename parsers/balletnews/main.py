import asyncio
from datetime import datetime
from lxml import etree, html
from stealth_browser import StealthBrowser


FEED_URL = "https://www.balletnews.co.uk/feed/"


import re

def extract_rss(page_html: str):
    match = re.search(r'<pre.*?>(.*?)</pre>', page_html, re.DOTALL | re.IGNORECASE)
    if not match:
        raise ValueError("Тег <pre> не найден")
    
    pre_text = match.group(1).strip()
    print(pre_text[:200])  # первые 200 символов
    return pre_text



def parse_feed(feed_text):
    tree = etree.fromstring(feed_text)
    return tree.xpath('//rss/channel/item')


def format_pubdate(pubdate_str):
    dt = datetime.strptime(pubdate_str, "%a, %d %b %Y %H:%M:%S %z")
    return dt.strftime("%d.%m.%Y")


async def get_image_src(browser, link):
    try:
        content = await browser.get_page_content(link, 5000, 'div.post-thumbnail.header > img', )
        tree = html.fromstring(content)
        img_elem = tree.cssselect('div.post-thumbnail.header > img')
        if img_elem:
            return img_elem[0].get('src')
        return None
    except Exception as e:
        print(f"Ошибка при получении изображения {link}: {e}")
        return None


async def main():
    browser = StealthBrowser(headless=True)
    await browser.start()

    feed = await browser.get_page_content(FEED_URL)
    print(feed)
    feed = extract_rss(feed)
    tree = etree.fromstring(feed.encode('utf-8'))

    with open('fetch/feed.xml', 'w', encoding='utf-8') as f:
        f.write(etree.tostring(tree, pretty_print=True, encoding="unicode"))

    cards = tree.xpath('//rss/channel/item')

    for card in cards:
        raw_date = card.xpath('pubDate')[0].text
        formatted_date = format_pubdate(raw_date)

        link = card.xpath('link')[0].text
        image_src = await get_image_src(browser, link)

        print(f"{formatted_date} | {link} | {image_src}")

    await browser.close()


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(main())
    loop.close()