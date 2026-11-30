import os
import feedparser
import requests
from deep_translator import GoogleTranslator

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL = os.getenv("TELEGRAM_CHANNEL")

RSS_FEEDS = [
    "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "https://cointelegraph.com/rss"
]

translator = GoogleTranslator(source="auto", target="fa")

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={
        "chat_id": CHANNEL,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    })

def main():
    sent_file = "sent_ids.txt"

    if os.path.exists(sent_file):
        with open(sent_file, "r") as f:
            sent = set(f.read().splitlines())
    else:
        sent = set()

    new_ids = []

    for feed_url in RSS_FEEDS:
        feed = feedparser.parse(feed_url)

        for item in reversed(feed.entries):
            news_id = item.get("id", item.get("link", ""))

            if not news_id or news_id in sent:
                continue

            title = item.get("title", "Crypto News")
            summary = item.get("summary", "")
            link = item.get("link", "")

            try:
                persian_title = translator.translate(title)
                persian_summary = translator.translate(summary[:800])
            except Exception:
                persian_title = title
                persian_summary = summary

            message = (
                "🌍 <b>CRYPTO NEWS</b>\n\n"
                f"<b>{title}</b>\n"
                f"{summary[:700]}\n\n"
                "🇦🇫 <b>اخبار ارزهای دیجیتالی</b>\n\n"
                f"<b>{persian_title}</b>\n"
                f"{persian_summary}\n\n"
                f"🔗 <a href='{link}'>Source / منبع خبر</a>"
            )

            try:
                response = requests.post(
                    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                    data={
                        "chat_id": CHANNEL,
                        "text": message,
                        "parse_mode": "HTML",
                        "disable_web_page_preview": True
                    },
                    timeout=30
                )

                if response.ok:
                    new_ids.append(news_id)

            except Exception as e:
                print("Error:", e)

    with open(sent_file, "a") as f:
        for news_id in new_ids:
            f.write(news_id + "\n")

if __name__ == "__main__":
    main()
