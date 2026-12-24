"""Keep the Soro blog articles in sitemap.xml up to date.

Only the /blog lines are touched. If Soro's list looks wrong (empty, broken,
or missing several known articles), nothing is written and the run fails.
"""
import json
import os
import re
import sys
import urllib.request
import xml.dom.minidom

API = os.environ.get(
    "SORO_API",
    "https://app.trysoro.com/api/embed/c2de11bc-a6d5-459b-b82b-25ecb2402da9/articles",
)
BLOG = "https://stonecraftusa.com/blog"
SITEMAP = "sitemap.xml"
MAX_REMOVED = 3
POST_LINE = re.compile(
    r"[ \t]*<url><loc>" + re.escape(BLOG) + r"\?post=([^<]+)</loc>.*?</url>\r?\n"
)


def fetch(page):
    req = urllib.request.Request(
        f"{API}?page={page}", headers={"User-Agent": "stonecraft-sitemap-updater"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def get_articles():
    found, page, total = {}, 1, 1
    while page <= total:
        data = fetch(page)
        total = int(data.get("totalPages") or 1)
        if total > 200:
            sys.exit("Unexpected page count from Soro; nothing changed.")
        for a in data["articles"]:
            slug, date = a["slug"], a["isoDate"][:10]
            if not re.fullmatch(r"[a-z0-9-]+", slug) or not re.fullmatch(
                r"\d{4}-\d\d-\d\d", date
            ):
                sys.exit(f"Unexpected article data: {slug!r} {date!r}; nothing changed.")
            found[slug] = date
        page += 1
    return found


def main():
    with open(SITEMAP, encoding="utf-8", newline="") as f:
        old = f.read()
    known = set(POST_LINE.findall(old))
    articles = get_articles()
    if not articles:
        sys.exit("Soro returned no articles; nothing changed.")
    removed = known - set(articles)
    if len(removed) > MAX_REMOVED:
        sys.exit(f"Soro is missing {len(removed)} known articles; nothing changed.")

    nl = "\r\n" if "\r\n" in old else "\n"
    # Newest first; ties sorted by address so the output never shuffles.
    ordered = sorted(sorted(articles.items()), key=lambda x: x[1], reverse=True)
    lines = "".join(
        f"  <url><loc>{BLOG}?post={s}</loc><lastmod>{d}</lastmod></url>{nl}"
        for s, d in ordered
    )
    new = POST_LINE.sub("", old)
    new = re.sub(
        r"(<loc>" + re.escape(BLOG) + r"</loc><lastmod>)[^<]*",
        lambda m: m.group(1) + ordered[0][1],
        new,
    )
    if new.count("</urlset>") != 1:
        sys.exit("sitemap.xml has an unexpected format; nothing changed.")
    new = new.replace("</urlset>", lines + "</urlset>")
    xml.dom.minidom.parseString(new.encode("utf-8"))

    print(f"{len(articles)} articles, added {sorted(set(articles) - known)}, removed {sorted(removed)}")
    if new != old:
        with open(SITEMAP, "w", encoding="utf-8", newline="") as f:
            f.write(new)


main()
