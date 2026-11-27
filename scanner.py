import json
import re
import hashlib
from pathlib import Path
from urllib.parse import quote, urljoin
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

BASE = "https://www.vinted.de"
CONFIG = Path("config.json")
SEEN = Path("seen.json")
ALERTS = Path("alerts.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/142.0 Safari/537.36",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}


def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def price_from_text(text):
    m = re.search(r"(\d+(?:[.,]\d{1,2})?)\s*€", text)
    if not m:
        return None
    return float(m.group(1).replace(",", "."))


def item_id(url, text):
    return hashlib.sha256((url + text).encode("utf-8")).hexdigest()[:20]


def matches(item_text, rule):
    t = item_text.lower()
    return any(k.lower() in t for k in rule["keywords"])


def scan_search(rule):
    url = f"{BASE}/catalog?search_text={quote(rule['query'])}&order=newest_first"
    r = requests.get(url, headers=HEADERS, timeout=25)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    results = []

    for a in soup.select("a[href]"):
        href = a.get("href", "")
        if "/items/" not in href:
            continue

        full = urljoin(BASE, href.split("?")[0])
        text = " ".join(a.stripped_strings)
        if not text:
            continue

        price = price_from_text(text)
        if price is None or price > rule["max_price"]:
            continue
        if not matches(text, rule):
            continue

        results.append({
            "title": text[:180],
            "price": price,
            "url": full,
            "rule": rule["name"],
            "id": item_id(full, text),
        })

        if len(results) >= 20:
            break

    # remove duplicates while preserving order
    unique = {}
    for x in results:
        unique[x["id"]] = x
    return list(unique.values())


def main():
    config = load_json(CONFIG, {"searches": []})
    seen = set(load_json(SEEN, []))
    all_new = []

    for rule in config["searches"]:
        try:
            found = scan_search(rule)
            for item in found:
                if item["id"] not in seen:
                    all_new.append(item)
                    seen.add(item["id"])
        except Exception as e:
            print(f"[ERROR] {rule['name']}: {e}")

    # Keep state bounded.
    seen_list = list(seen)[-5000:]
    save_json(SEEN, seen_list)

    payload = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "new_items": all_new,
    }
    save_json(ALERTS, payload)

    print(f"New matching items: {len(all_new)}")
    for item in all_new:
        print(f"- {item['price']:.2f} EUR | {item['rule']} | {item['url']}")


if __name__ == "__main__":
    main()
