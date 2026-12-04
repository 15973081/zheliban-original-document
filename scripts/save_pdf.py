"""Save the original PDF referenced by a Zheliban share link or reader."""

import argparse
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen

import pymupdf


def reader_url(url):
    parts = urlsplit(url)
    if parts.hostname == "portal.zjzwfw.gov.cn":
        url = parse_qs(parts.query).get("goto", [url])[0]
        parts = urlsplit(url)
    if parts.scheme == "zwfw":
        url = parse_qs(parts.query)["h5Url"][0]
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError("需要完整的 HTTP 或 HTTPS 文档链接")
    return url


def fetch(url, target, referer=None):
    headers = {"Referer": referer} if referer else {}
    with urlopen(Request(url, headers=headers), timeout=45) as response:
        with target.open("wb") as stream:
            shutil.copyfileobj(response, stream)
        return response.geturl()


def save(link, destination):
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent) as directory:
        payload = Path(directory) / "response"
        page = fetch(reader_url(link), payload)
        with payload.open("rb") as stream:
            is_pdf = b"%PDF-" in stream.read(1024)
        if not is_pdf:
            html = payload.read_text("utf-8", errors="replace")
            match = re.search(r"""\bDEFAULT_URL\s*=\s*(["'])(.*?)\1""", html)
            if not match:
                raise ValueError("页面未提供 DEFAULT_URL，请检查阅读器的下载入口")
            fetch(urljoin(page, match[2]), payload, page)
        with pymupdf.open(payload) as doc:
            if not doc.is_pdf or not doc.page_count:
                raise ValueError("下载响应不是有效的 PDF")
            print(f"{doc.page_count} 页，{payload.stat().st_size} 字节")
        # Windows rename preserves an existing destination on a name collision.
        payload.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("link")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    save(args.link, args.destination)
