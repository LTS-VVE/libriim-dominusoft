"""Look up books on Google Books by ISBN."""
import json
import urllib.parse
import urllib.request

from django.conf import settings
from django.utils.html import strip_tags

API = "https://www.googleapis.com/books/v1/volumes"
JUNK = ("condition", "binding", "item weight", "isbn 10", "isbn 13",
        "abebooks", "publication year", "illustrator")
LANGUAGES = {"sq", "en", "it", "fr", "de"}


def clean_isbn(isbn):
    return isbn.replace("-", "").replace(" ", "")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "LibriIm/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read()


def clean_description(text):
    text = strip_tags(text or "").strip()
    low = text.lower()
    if sum(word in low for word in JUNK) >= 2:  # looks like a seller listing
        return ""
    return text


def lookup(isbn):
    """Returns Google's volumeInfo dict, or None if the ISBN is unknown."""
    params = {"q": f"isbn:{clean_isbn(isbn)}", "maxResults": 5}
    if settings.GOOGLE_BOOKS_API_KEY:
        params["key"] = settings.GOOGLE_BOOKS_API_KEY
    data = json.loads(get(f"{API}?{urllib.parse.urlencode(params)}"))
    items = [i["volumeInfo"] for i in data.get("items", [])]
    if not items:
        return None

    info = items[0]
    # Use the first real description, skipping seller listings
    info["description"] = next(
        (d for d in (clean_description(i.get("description")) for i in items) if d), ""
    )
    return info


def cover_url(info):
    links = (info or {}).get("imageLinks", {})
    url = links.get("thumbnail") or links.get("smallThumbnail")
    if url:
        url = url.replace("http://", "https://").replace("&edge=curl", "")
    return url


def year(info):
    value = (info or {}).get("publishedDate", "")[:4]
    return int(value) if value.isdigit() else None


def language(info):
    code = (info or {}).get("language", "")
    return code if code in LANGUAGES else "other"
