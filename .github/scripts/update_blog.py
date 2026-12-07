"""Write the latest posts from vivekbhange.tech/rss.xml into README.md, between the BLOG markers.

Run by .github/workflows/blog.yml once a day. Standard library only, so the workflow installs nothing.
"""
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://vivekbhange.tech/rss.xml"
COUNT = 5
START, END = "<!-- BLOG:START -->", "<!-- BLOG:END -->"

req = urllib.request.Request(FEED, headers={"User-Agent": "vivek-bhange-readme-updater"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())

lines = []
for item in root.iter("item"):
    title = item.findtext("title", "").strip()
    link = item.findtext("link", "").strip()
    date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%d %b %Y")
    lines.append(f"- [{title}]({link}) <sub>· {date}</sub>")
    if len(lines) == COUNT:
        break

readme = Path("README.md")
text = readme.read_text(encoding="utf-8")
block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
if new != text:
    readme.write_text(new, encoding="utf-8")
    print("README updated")
else:
    print("No new posts")
