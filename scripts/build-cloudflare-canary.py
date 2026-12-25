#!/usr/bin/env python3
"""Stage only the explicitly public learning-theory/P3 assets for a canary."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import sys
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "cloudflare"
GAMES = (
    "vapnik-chervonenkis-game.html", "rademacher-calculator.html",
    "overfitting-explorer.html", "padic-gibbs-explorer.html",
    "cn2_learning_game.html", "network-analysis-playground.html",
    "p3-recommendation-engine.html",
)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and key in {"href", "src"}:
                url = urlsplit(value)
                if not url.scheme and not url.netloc and url.path:
                    self.links.append(unquote(url.path))

def verify(site, expected):
    files = sorted(p for p in site.rglob("*") if p.is_file())
    if {p.relative_to(site).as_posix() for p in files} != set(expected):
        raise RuntimeError(f"Unexpected public asset set: {site}")
    if len(files) > 20_000 or any(p.stat().st_size > 25 * 1024**2 for p in files):
        raise RuntimeError("Cloudflare Workers Free asset limit exceeded")
    for file in files:
        if file.suffix == ".html":
            parser = Links()
            parser.feed(file.read_text(encoding="utf-8"))
            for target in parser.links:
                path = (site / target.lstrip("/")) if target.startswith("/") else (file.parent / target)
                if not path.resolve().is_relative_to(site.resolve()) or not path.is_file():
                    raise RuntimeError(f"Broken local link: {file.name}: {target}")
    print(f"{site.name}: {len(files)} assets; {sum(p.stat().st_size for p in files):,} bytes; largest {max(p.stat().st_size for p in files):,} bytes")

def main():
    if OUT.exists():
        raise SystemExit(f"Generated directory already exists; remove {OUT.relative_to(ROOT)} before a fresh build.")
    OUT.mkdir(parents=True)
    learning = OUT / "learning"
    p3 = OUT / "p3"
    learning.mkdir()
    p3.mkdir()
    # Match the production GitHub Actions Pandoc recipe without overwriting tracked index.html.
    with tempfile.TemporaryDirectory() as tmp:
        body = Path(tmp) / "README_body.md"
        body.write_text("".join((ROOT / "README.md").read_text(encoding="utf-8").splitlines(keepends=True)[7:]), encoding="utf-8")
        subprocess.run(["pandoc", str(body), "-o", str(learning / "index.html"),
                        "--template=index-template.html", "--css=index-style.css",
                        "--metadata", "title=Learning Theory Games"], cwd=ROOT, check=True)
    for name in (*GAMES, "index-style.css"):
        shutil.copyfile(ROOT / name, learning / name)
    shutil.copyfile(ROOT / "p3-recommendation-engine.html", p3 / "index.html")
    shutil.copyfile(ROOT / "p3-recommendation-engine.html", p3 / "p3-recommendation-engine.html")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    for site in (learning, p3):
        (site / "build.json").write_text(json.dumps({"revision": revision}) + "\n", encoding="utf-8")
    verify(learning, ("index.html", "index-style.css", *GAMES, "build.json"))
    verify(p3, ("index.html", "p3-recommendation-engine.html", "build.json"))
    if "--canary" in sys.argv:
        for site in (learning, p3):
            (site / "_headers").write_text("/*\n  X-Robots-Tag: noindex\n", encoding="utf-8")

if __name__ == "__main__":
    main()
