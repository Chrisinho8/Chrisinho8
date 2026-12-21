"""Builds card_dark.svg and card_light.svg for the profile README.

Edit INFO to change the text. Star, repo, follower and job tracker numbers
are fetched live; if a request fails the last saved values are used.
Only the Python standard library is needed.
"""
import json
import os
import pathlib
import urllib.request
from html import escape

HERE = pathlib.Path(__file__).parent
USER = "Chrisinho8"
TRACKER = (f"https://raw.githubusercontent.com/{USER}/"
           "DACH-data-job-market/main/docs/data/meta.json")
CACHE = HERE / "stats.json"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def github_stats():
    user = fetch(f"https://api.github.com/users/{USER}")
    repos = fetch(f"https://api.github.com/users/{USER}/repos?per_page=100")
    return {"repos": user["public_repos"], "followers": user["followers"],
            "stars": sum(r["stargazers_count"] for r in repos
                         if not r["fork"])}


def tracker_stats():
    meta = fetch(TRACKER)
    return {"postings": meta["live_postings"], "employers": meta["employers"]}


stats = json.loads(CACHE.read_text())
for source in (github_stats, tracker_stats):
    try:
        stats.update(source())
    except Exception as e:                      # keep the last good numbers
        print(f"{source.__name__} failed, using saved values: {e}")
CACHE.write_text(json.dumps(stats, indent=1) + "\n")

# None = empty line, one string = section title, pair = label and value
INFO = [
    "chris@vienna",
    ("Role", "Associate Consultant, Data Engineering"),
    ("Location", "Vienna, Austria"),
    ("Education", "BSc Business Analytics, VU Amsterdam"),
    ("Certified", "Databricks Data Engineer Associate"),
    ("Focus", "ETL/ELT pipelines, RAG"),
    ("Speaks", "German (native), English (C1)"),
    None,
    "Stack",
    ("Languages", "Python, SQL, Scala, Java"),
    ("Data", "Databricks, PySpark, Spark SQL, Delta Lake"),
    ("Cloud", "AWS"),
    ("ML", "scikit-learn, XGBoost"),
    ("GenAI", "RAG, Knowledge Graphs, MCP, Claude API"),
    ("Tools", "Git, GitHub, Docker, CI/CD"),
    ("Reporting", "Tableau, Databricks AI/BI"),
    None,
    "DACH Job Market Tracker",
    ("Live postings", f"{stats['postings']:,}"),
    ("Employers", f"{stats['employers']:,}"),
    ("Refresh", "daily, Databricks"),
    None,
    "GitHub",
    ("Stars", f"{stats['stars']:,}"),
    ("Repos", f"{stats['repos']:,}"),
    ("Followers", f"{stats['followers']:,}"),
]

THEMES = {
    "dark": dict(bg="#161b22", edge="#30363d", art="#c9d1d9", text="#c9d1d9",
                 key="#ffa657", val="#a5d6ff", dim="#6e7681"),
    "light": dict(bg="#f6f8fa", edge="#d0d7de", art="#24292f", text="#24292f",
                  key="#953800", val="#0a3069", dim="#8c959f"),
}

W, H = 980, 520
ART_X, ART_W, ART_LH = 22, 418, 6.1
INFO_X, INFO_COLS, CW, INFO_LH = 470, 58, 8.4, 18.6
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
NB = "\u00a0"                                   # keeps runs of spaces intact


def span(cls, s):
    return f'<tspan class="{cls}">{escape(s.replace(" ", NB))}</tspan>'


def info_line(item):
    if isinstance(item, str):
        return (span("text", item + " ")
                + span("dim", "─" * (INFO_COLS - len(item) - 1)))
    label, value = item
    dots = INFO_COLS - len(label) - len(value) - 3
    assert dots > 0, f"line too long: {label}: {value}"
    return (span("key", label) + span("dim", ": " + "." * dots + " ")
            + span("val", value))


def build(theme):
    c = THEMES[theme]
    art = (HERE / f"portrait_{theme}.txt").read_text().rstrip("\n").split("\n")
    cols = max(map(len, art))
    y0 = (H - len(art) * ART_LH) / 2 + ART_LH - 1
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" aria-labelledby="t">',
        '<title id="t">Christoph Ruckensteiner, Associate Consultant, Data Engineering, '
        'in Vienna</title>',
        f'<style>text{{font-family:{FONT}}}.art{{font-size:6px;font-weight:700;'
        f'fill:{c["art"]}}}.info{{font-size:14px}}'
        + "".join(f'.{k}{{fill:{c[k]}}}' for k in ("text", "key", "val", "dim"))
        + '.text{font-weight:700}</style>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" '
        f'fill="{c["bg"]}" stroke="{c["edge"]}"/>',
    ]
    # textLength pins every line to the same width whatever font is installed
    for i, line in enumerate(art):
        if line.strip():
            s = escape(line.ljust(cols).replace(" ", NB))
            out.append(f'<text class="art" x="{ART_X}" y="{y0+i*ART_LH:.1f}" '
                       f'textLength="{ART_W}">{s}</text>')
    y0 = (H - (len(INFO) - 1) * INFO_LH) / 2 + 5
    for i, item in enumerate(INFO):
        if item:
            out.append(f'<text class="info" x="{INFO_X}" '
                       f'y="{y0+i*INFO_LH:.1f}" '
                       f'textLength="{INFO_COLS*CW:.1f}">{info_line(item)}</text>')
    (HERE / f"card_{theme}.svg").write_text("\n".join(out + ["</svg>"]) + "\n",
                                            encoding="utf-8")


for theme in THEMES:
    build(theme)
print("cards built:", stats)
