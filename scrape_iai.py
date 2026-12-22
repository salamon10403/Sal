"""Rebuild iai_papers.json with links to the official IAI files. Downloads no papers."""
import json, re, time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE = "https://actuariesindia.org/question-paper-solutions"
session = requests.Session()

def get(params):
    time.sleep(1)  # be polite to the server
    r = session.get(BASE, params=params, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

def link(cell):
    a = cell.find("a", href=True)
    url = urljoin(BASE, a["href"]) if a else ""
    return url if url.startswith("https://actuariesindia.org/") else ""

def main():
    select = get({}).find("select", {"name": "field_subject_target_id"})
    if not select:
        raise SystemExit("Subject list not found: the IAI page has changed.")
    records = {}
    for opt in select.find_all("option"):
        sid = opt.get("value", "")
        if not sid.isdigit():
            continue
        page = 0
        while True:
            soup = get({"field_year_target_id": "All", "field_subject_target_id": sid, "page": page})
            for row in soup.find_all("tr"):
                c = row.find_all("td")
                if len(c) < 4:
                    continue
                code = re.search(r"\b(C[BMPAST]\d[A-Z]?|S[APT]\d)\b", c[1].get_text() + " " + opt.get_text(), re.I)
                year = re.search(r"\b20\d\d\b", c[2].get_text())
                month = re.search(r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec", c[2].get_text(), re.I)
                if not (code and year and month):
                    print("Skipped:", row.get_text(" ", strip=True))
                    continue
                key = (code[1].upper(), year[0], month[0].title())
                rec = records.setdefault(key, dict(board="IAI", subjectCode=key[0], year=key[1], month=key[2], questionUrl="", solutionUrl=""))
                rec["questionUrl"] = link(c[3]) or rec["questionUrl"]
                if len(c) > 4:
                    rec["solutionUrl"] = link(c[4]) or rec["solutionUrl"]
            if not soup.select_one("li.pager__item--next, a[rel=next]"):
                break
            page += 1
    if not records:
        raise SystemExit("No papers found; the old file was kept.")
    with open("iai_papers.json", "w", encoding="utf-8") as f:
        json.dump(list(records.values()), f, indent=1)
    print(len(records), "records saved")

if __name__ == "__main__":
    main()
