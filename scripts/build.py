#!/usr/bin/env python3
"""Build static TIOS website from YAML data files into dist/."""

import html
import json
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Error: PyYAML is required. Install with: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TEMPLATE_PATH = ROOT / "templates" / "index.html"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"


def load_yaml(filename: str) -> dict:
    path = DATA_DIR / filename
    if not path.exists():
        sys.exit(f"Missing required data file: {path}")
    try:
        content = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        sys.exit(f"YAML syntax error in {filename}:\n{exc}")
    if not isinstance(content, dict):
        sys.exit(f"Expected a YAML mapping at top level of {filename}")
    return content


def validate_seminars(seminars: list) -> None:
    required = ["id", "status", "year", "date", "speaker", "title"]
    seen_ids = set()
    for idx, item in enumerate(seminars, start=1):
        for key in required:
            if not item.get(key):
                sys.exit(f"seminars.yml entry #{idx} is missing required field '{key}'")
        if item["status"] not in ("upcoming", "past"):
            sys.exit(
                f"seminars.yml entry '{item['id']}' has invalid status "
                f"'{item['status']}' (must be 'upcoming' or 'past')"
            )
        if item["id"] in seen_ids:
            sys.exit(f"Duplicate seminar id found in seminars.yml: '{item['id']}'")
        seen_ids.add(item["id"])


def build() -> None:
    site = load_yaml("site.yml")
    seminars_doc = load_yaml("seminars.yml")
    organizers_doc = load_yaml("organizers.yml")

    seminars = seminars_doc.get("seminars") or []
    organizers = organizers_doc.get("organizers") or []
    validate_seminars(seminars)

    payload = {
        "site": site,
        "seminars": seminars,
        "organizers": organizers,
    }

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")

    cname = ROOT / "CNAME"
    if cname.exists():
        shutil.copy2(cname, DIST_DIR / "CNAME")

    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    json_str = json.dumps(payload, ensure_ascii=False).replace("</", "<\/")

    title = html.escape(site.get("title", {}).get("en", "TIOS"))
    desc = html.escape(site.get("subtitle", {}).get("en", ""))

    rendered = (
        template.replace("{{SITE_TITLE}}", title)
        .replace("{{SITE_DESCRIPTION}}", desc)
        .replace("{{TIOS_DATA_JSON}}", json_str)
    )
    (DIST_DIR / "index.html").write_text(rendered, encoding="utf-8")
    print(f"Build succeeded: {len(seminars)} seminar(s), {len(organizers)} organizer(s) -> dist/")


if __name__ == "__main__":
    build()
