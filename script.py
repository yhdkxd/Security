import feedparser
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json
import os
from datetime import datetime

EMAIL_SENDER = os.environ.get("EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")
EMAIL_RECEIVER = os.environ.get("EMAIL_RECEIVER")

RSS_FEEDS = [
    "https://feeds.feedburner.com/TheHackersNews",
    "https://www.bleepingcomputer.com/feed/",
    "https://krebsonsecurity.com/feed/",
]

SEEN_FILE = "seen_articles.json"

def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

def fetch_news():
    new_items = []
    seen = load_seen()
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            if entry.link not in seen:
                new_items.append({
                    "title": entry.title,
                    "link": entry.link,
                    "summary": entry.get("summary", "")[:300]
                })
                seen.add(entry.link)
    save_seen(seen)
    return new_items

def send_email(items):
    if not items:
        print("مفيش أخبار جديدة.")
        return

    body = f"<h2>أخبار الاختراقات - {datetime.now().strftime('%Y-%m-%d')}</h2>"
    for item in items:
        body += f"<h3><a href='{item['link']}'>{item['title']}</a></h3>"
        body += f"<p>{item['summary']}...</p><hr>"

    msg = MIMEMultipart()
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER
    msg["Subject"] = f"🔐 أخبار أمنية جديدة ({len(items)})"
    msg.attach(MIMEText(body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
    print("تم إرسال الإيميل ✅")

if __name__ == "__main__":
    items = fetch_news()
    send_email(items) 
