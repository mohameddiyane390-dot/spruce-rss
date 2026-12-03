import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from bs4 import BeautifulSoup
from urllib.parse import urljoin

TARGET_URL = "https://www.thespruceeats.com/best-kitchen-products-4162152"
OUTPUT_FILE = "feed.xml"

req = urllib.request.Request(
    TARGET_URL,
    headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    },
)
html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="ignore")
soup = BeautifulSoup(html, "html.parser")

seen = set()
items = []
for a in soup.find_all("a", href=True):
    href = urljoin(TARGET_URL, a["href"])
    title = " ".join(a.get_text().split())
    if (
        "thespruceeats.com" in href
        and len(title) > 25
        and href not in seen
        and "#" not in href
    ):
        seen.add(href)
        items.append((title, href))
    if len(items) >= 25:
        break

rss = ET.Element("rss", version="2.0")
channel = ET.SubElement(rss, "channel")
ET.SubElement(channel, "title").text = "Spruce Eats Kitchen Feed"
ET.SubElement(channel, "link").text = TARGET_URL
ET.SubElement(channel, "description").text = "Auto-generated feed"

now_str = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
for title, link in items:
    item = ET.SubElement(channel, "item")
    ET.SubElement(item, "title").text = title
    ET.SubElement(item, "link").text = link
    ET.SubElement(item, "guid").text = link
    ET.SubElement(item, "pubDate").text = now_str

tree = ET.ElementTree(rss)
ET.indent(tree, space="  ")
tree.write(OUTPUT_FILE, encoding="utf-8", xml_declaration=True)
print(f"Generated {len(items)} items")
