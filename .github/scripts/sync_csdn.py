"""Update only the marked list in the published static homepage."""

from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
from html import escape, unescape
from pathlib import Path
import re
from urllib.request import urlopen
from xml.etree import ElementTree


HOME = Path(__file__).resolve().parents[2] / "index.html"
AUTHOR = "lei_LA"
FEED = f"https://rss.csdn.net/{AUTHOR}/rss/map"
PROFILE = f"https://blog.csdn.net/{AUTHOR}"
BEIJING = timezone(timedelta(hours=8))
START, END = "<!-- csdn:start -->", "<!-- csdn:end -->"


def latest_posts(feed):
    posts = {}
    for item in ElementTree.fromstring(feed).findall("channel/item"):
        url = item.findtext("link", "").strip().split("?")[0]
        title = " ".join(item.findtext("title", "").split())
        if not title or not re.fullmatch(re.escape(PROFILE) + r"/article/details/[0-9]+", url):
            continue
        published = parsedate_to_datetime(item.findtext("pubDate", "")).astimezone(BEIJING)
        summary = unescape(re.sub(r"<[^>]+>", " ", item.findtext("description", "")))
        summary = " ".join(summary.split())
        # The lecture summaries introduce the same course and lecture as the title.
        summary = re.sub(r"^这一篇整理.{1,60}的重点：", "", summary)
        if len(summary) > 80:
            cut = max(summary.rfind(mark, 36, 80) for mark in "，、；。")
            if cut < 0:
                cut = 80
            summary = summary[:cut] + ("。" if summary[cut] == "。" else "…")
        posts[url] = (published, title, summary, url)

    if len(posts) < 2:
        raise ValueError("Incomplete CSDN feed. Keeping the existing blog list.")
    return sorted(posts.values(), key=lambda post: post[0], reverse=True)[:3]


def card(published, title, summary, url):
    series, _, topic = title.partition("：")
    heading = escape(title)
    if topic.strip() and 0 < len(series) <= 30:
        heading = f"<span>{escape(series)}：</span>{escape(topic.strip())}"
    preview = f"\n                <p>{escape(summary)}</p>" if summary else ""
    return f"""            <li>
              <a class="blog-post" href="{escape(url)}" target="_blank" rel="noopener noreferrer"
                 aria-label="{escape(title)}，在新标签页阅读 CSDN 原文">
                <h3>{heading}</h3>{preview}
                <div class="blog-meta">
                  <time datetime="{published:%Y-%m-%d}">{published:%Y.%m.%d}</time>
                  <span>阅读原文 <span aria-hidden="true">↗</span></span>
                </div>
              </a>
            </li>"""


def update(page, feed):
    before, start, tail = page.partition(START)
    _, end, after = tail.partition(END)
    if not start or not end:
        raise ValueError("Missing CSDN markers in index.html")
    cards = "\n".join(card(*post) for post in latest_posts(feed))
    return f"{before}{start}\n{cards}\n            {end}{after}"


if __name__ == "__main__":
    with urlopen(FEED, timeout=30) as response:
        feed = response.read()
    current = HOME.read_text(encoding="utf-8")
    updated = update(current, feed)
    if current != updated:
        HOME.write_text(updated, encoding="utf-8", newline="\n")
        print("Updated the CSDN posts in index.html.")
    else:
        print("The CSDN posts are up to date.")
