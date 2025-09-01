# extract.py
import re, requests, tldextract
from bs4 import BeautifulSoup
from langdetect import detect

URL_RE = re.compile(r'https?://\S+')

def fetch_url(u: str) -> str:
    try:
        r = requests.get(u, timeout=10, headers={"User-Agent":"Mozilla/5.0"})
        r.raise_for_status()
        return r.text
    except Exception:
        return ""

def html_to_text(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.string or "").strip() if soup.title else ""
    # Naive paragraph pull; replace with boilerplate remover if needed (trafilatura/readability-lxml)
    paras = " ".join([p.get_text(" ", strip=True) for p in soup.find_all("p")])[:3000]
    return {"title": title, "body": paras}

def normalize_input(text: str) -> dict:
    url_match = URL_RE.search(text)
    if url_match:
        url = url_match.group(0)
        html = fetch_url(url)
        meta = html_to_text(html) if html else {"title":"", "body":""}
        lang = detect(meta["title"] + " " + meta["body"]) if (meta["title"] or meta["body"]) else "en"
        return {"type":"url", "url":url, "title":meta["title"], "body":meta["body"], "lang":lang}
    # Plain claim
    lang = detect(text) if text else "en"
    return {"type":"text", "title":"", "body":text, "lang":lang}