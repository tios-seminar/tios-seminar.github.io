#!/usr/bin/env python3
"""Static site generator for TIOS (Refined Academic Navy Editorial Layout)."""

from __future__ import annotations

import html
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"

FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E"
    "%3Crect width='24' height='24' rx='5' fill='%231b3a72'/%3E"
    "%3Ctext x='12' y='17' text-anchor='middle' font-family='Georgia,serif' font-size='15' fill='%23ffffff'%3ET%3C/text%3E"
    "%3C/svg%3E"
)

GOOGLE_FONTS_LINK = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Source+Serif+4:opsz,wght@8..60,400;8..60,500&display=swap" rel="stylesheet">'


def esc(value: str | None) -> str:
    return html.escape(str(value or "").strip(), quote=True)


def load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def format_date_full(date_str: str) -> str:
    dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
    return f"{dt.strftime('%A')}, {dt.day} {dt.strftime('%B %Y')}"


def format_date_short(date_str: str) -> str:
    dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
    return f"{dt.day} {dt.strftime('%B %Y')}"


def render_person(name: str | None, affiliation: str | None, url: str | None = None) -> str:
    n = esc(name)
    if not n:
        return ""
    name_html = (
        f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer" class="inline-link">{n}</a>'
        if (url or "").strip()
        else n
    )
    aff = esc(affiliation)
    return f'{name_html} <span class="affil">&middot; {aff}</span>' if aff else name_html


def render_shell(site: dict, active_nav: str, page_title: str, main_html: str) -> str:
    short_name = esc(site.get("short_name", "TIOS"))
    full_title = esc(site.get("title", "Theoretical Industrial Organization Seminar"))
    year = esc(site.get("copyright_year", "2026"))

    def nav_link(href: str, label: str, key: str) -> str:
        cls = ' class="active"' if active_nav == key else ""
        return f'<a href="{href}"{cls}>{label}</a>'

    nav_html = "\n        ".join([
        nav_link("/", "Home", "home"),
        nav_link("/past/", "Past Seminars", "past"),
        nav_link("/join/", "Join Us", "join"),
    ])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(site.get('lead', ''))}">
  <link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
  {GOOGLE_FONTS_LINK}
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a href="/" class="brand" aria-label="{short_name} Home">{short_name}</a>
      <nav class="site-nav" aria-label="Primary">
        {nav_html}
      </nav>
    </div>
  </header>

  <main>
{main_html}
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <span>&copy; {year} {short_name}</span>
      <span>{full_title}</span>
    </div>
  </footer>
</body>
</html>
"""


def render_organizers_line(site: dict) -> str:
    orgs = site.get("organizers") or []
    if not orgs:
        return ""
    parts = []
    for o in orgs:
        name = esc(o.get("name"))
        url = str(o.get("url") or "").strip()
        if not name:
            continue
        if url:
            parts.append(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer" class="inline-link">{name}</a>')
        else:
            parts.append(name)
    if not parts:
        return ""
    joined = " and ".join(parts) if len(parts) == 2 else ", ".join(parts)
    label = "Organizer:" if len(parts) == 1 else "Organizers:"
    return f'<p class="hero-organizers"><span class="meta-label-inline">{label}</span>{joined}</p>'


def build_home(site: dict, upcoming: list[dict]) -> str:
    title = esc(site.get("title", "Theoretical Industrial Organization Seminar"))
    lead = esc(site.get("lead", ""))
    organizers_html = render_organizers_line(site)

    if upcoming:
        s = upcoming[0]
        session = esc(s.get("session", ""))
        date_str = str(s.get("date", "")).strip()
        time_str = str(s.get("time", "")).strip()
        date_display = format_date_full(date_str) if date_str else ""
        time_display = f"{esc(time_str)} (UTC+8, Beijing Time)" if time_str else ""
        date_line = f"{esc(date_display)} &middot; {time_display}" if date_display and time_display else esc(date_display or time_display)

        talk_title = esc(s.get("title") or "Title to Be Announced")
        presenter_html = render_person(s.get("presenter"), s.get("presenter_affiliation"), s.get("presenter_url"))
        discussant_html = render_person(s.get("discussant"), s.get("discussant_affiliation"), s.get("discussant_url"))
        venue = esc(s.get("venue") or "Emailed upon registration")
        reg_url = str(s.get("registration_url") or (site.get("join") or {}).get("questionnaire_url") or "").strip()

        meta_rows = []
        if date_line:
            meta_rows.append(f"<dt>Time</dt><dd>{date_line}</dd>")
        if presenter_html:
            meta_rows.append(f"<dt>Presenter</dt><dd>{presenter_html}</dd>")
        if discussant_html:
            meta_rows.append(f"<dt>Discussant</dt><dd>{discussant_html}</dd>")
        if reg_url:
            venue_dd = (
                f'<span class="venue-inline">'
                f'<span>{venue}</span>'
                f'<span class="venue-sep">&middot;</span>'
                f'<a href="{esc(reg_url)}" target="_blank" rel="noopener noreferrer" class="inline-link">Register via questionnaire &rarr;</a>'
                f'</span>'
            )
        else:
            venue_dd = venue
        meta_rows.append(f"<dt>Venue</dt><dd>{venue_dd}</dd>")

        badge_html = f'<div class="seminar-badge">Seminar {session}</div>' if session else ""

        next_card = f"""        <article class="card">
          {badge_html}
          <h2 class="seminar-title">{talk_title}</h2>
          <dl class="seminar-meta">
            {" ".join(meta_rows)}
          </dl>
        </article>"""
    else:
        next_card = '<div class="card"><p class="empty-note">The next seminar will be announced soon.</p></div>'

    main_html = f"""    <section class="hero-band">
      <div class="wrap">
        <h1>{title}</h1>
        <p class="hero-lead">{lead}</p>
        {organizers_html}
      </div>
    </section>

    <section class="content-band">
      <div class="wrap">
        <div class="section-heading">Next Seminar</div>
{next_card}
      </div>
    </section>"""
    return render_shell(site, "home", f"{site.get('short_name', 'TIOS')} — {site.get('title', '')}", main_html)


def build_past(site: dict, past: list[dict]) -> str:
    if not past:
        body_html = """        <div class="card">
          <p class="empty-note">Past seminars will be listed here following the first session.</p>
        </div>"""
    else:
        by_year: dict[str, list[dict]] = defaultdict(list)
        for s in past:
            y = str(s.get("date", ""))[:4] or "Archive"
            by_year[y].append(s)
        groups = []
        for y in sorted(by_year.keys(), reverse=True):
            items = []
            for s in by_year[y]:
                date_disp = format_date_short(str(s.get("date", ""))) if s.get("date") else ""
                talk_title = esc(s.get("title") or "Untitled")
                people = []
                if s.get("presenter"):
                    people.append("Presenter: " + render_person(s.get("presenter"), s.get("presenter_affiliation"), s.get("presenter_url")))
                if s.get("discussant"):
                    people.append("Discussant: " + render_person(s.get("discussant"), s.get("discussant_affiliation"), s.get("discussant_url")))
                links = []
                if s.get("paper_url"):
                    links.append(f'<a href="{esc(s["paper_url"])}" target="_blank" rel="noopener noreferrer" class="inline-link">Working paper</a>')
                if s.get("slides_url"):
                    links.append(f'<a href="{esc(s["slides_url"])}" target="_blank" rel="noopener noreferrer" class="inline-link">Slides</a>')
                if s.get("recording_url"):
                    links.append(f'<a href="{esc(s["recording_url"])}" target="_blank" rel="noopener noreferrer" class="inline-link">Recording</a>')
                links_html = f'<div class="past-links">{" ".join(links)}</div>' if links else ""
                items.append(
                    f'<article class="past-item">'
                    f'<div class="past-date">{esc(date_disp)}</div>'
                    f'<h2 class="past-title">{talk_title}</h2>'
                    f'<div class="past-people">{" &nbsp;&middot;&nbsp; ".join(people)}</div>'
                    f'{links_html}'
                    f'</article>'
                )
            groups.append(
                f'<div class="year-group">'
                f'<div class="section-heading">{esc(y)}</div>'
                f'<div class="past-list">{" ".join(items)}</div>'
                f'</div>'
            )
        body_html = "\n".join(groups)

    main_html = f"""    <section class="subpage-band">
      <div class="wrap">
        <h1>Past Seminars</h1>
      </div>
    </section>

    <section class="content-band">
      <div class="wrap">
{body_html}
      </div>
    </section>"""
    return render_shell(site, "past", f"Past Seminars — {site.get('short_name', 'TIOS')}", main_html)


def build_join(site: dict) -> str:
    join_cfg = site.get("join") or site.get("contact") or {}
    intro = esc(join_cfg.get("intro", "Interested in attending or presenting a working paper? Please complete our short registration questionnaire."))
    q_label = esc(join_cfg.get("questionnaire_label", "Registration Questionnaire"))
    q_url = str(join_cfg.get("questionnaire_url") or "").strip()
    email = str(join_cfg.get("email") or "").strip()

    q_html = (
        f'<div class="join-action"><a href="{esc(q_url)}" target="_blank" rel="noopener noreferrer" class="btn-primary">{q_label} &rarr;</a></div>'
        if q_url
        else ""
    )
    email_html = (
        f'<div class="join-email">Email: <a href="mailto:{esc(email)}" class="inline-link">{esc(email)}</a></div>'
        if email
        else ""
    )

    main_html = f"""    <section class="subpage-band">
      <div class="wrap">
        <h1>Join Us</h1>
      </div>
    </section>

    <section class="content-band">
      <div class="wrap">
        <div class="card">
          <p class="join-text">{intro}</p>
          {q_html}
          {email_html}
        </div>
      </div>
    </section>"""
    return render_shell(site, "join", f"Join Us — {site.get('short_name', 'TIOS')}", main_html)


def build_contact_redirect() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="refresh" content="0; url=/join/">
  <link rel="canonical" href="/join/">
  <title>Redirecting to Join Us</title>
</head>
<body>
  <p>Redirecting to <a href="/join/">Join Us</a>...</p>
</body>
</html>
"""


def build_404(site: dict) -> str:
    main_html = """    <section class="subpage-band">
      <div class="wrap">
        <h1>Page Not Found</h1>
      </div>
    </section>

    <section class="content-band">
      <div class="wrap">
        <div class="card">
          <p class="empty-note" style="margin-bottom: 18px;">The requested page does not exist.</p>
          <a href="/" class="inline-link">Return to Home &rarr;</a>
        </div>
      </div>
    </section>"""
    return render_shell(site, "", f"404 — {site.get('short_name', 'TIOS')}", main_html)


def main() -> None:
    site = load_yaml(DATA_DIR / "site.yml")
    seminars_doc = load_yaml(DATA_DIR / "seminars.yml")
    seminars = seminars_doc.get("seminars") or []

    upcoming = sorted(
        [s for s in seminars if str(s.get("status", "")).lower() == "upcoming"],
        key=lambda x: str(x.get("date", "9999-99-99")),
    )
    past = sorted(
        [s for s in seminars if str(s.get("status", "")).lower() == "past"],
        key=lambda x: str(x.get("date", "")),
        reverse=True,
    )

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "past").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "join").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "contact").mkdir(parents=True, exist_ok=True)

    shutil.copy2(ASSETS_DIR / "style.css", DIST_DIR / "assets" / "style.css")

    (DIST_DIR / "index.html").write_text(build_home(site, upcoming), encoding="utf-8")
    (DIST_DIR / "past" / "index.html").write_text(build_past(site, past), encoding="utf-8")
    (DIST_DIR / "join" / "index.html").write_text(build_join(site), encoding="utf-8")
    (DIST_DIR / "contact" / "index.html").write_text(build_contact_redirect(), encoding="utf-8")
    (DIST_DIR / "404.html").write_text(build_404(site), encoding="utf-8")

    base_url = str(site.get("site_url") or "https://tios-seminar.github.io").rstrip("/")
    urls = [f"{base_url}/", f"{base_url}/past/", f"{base_url}/join/"]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8")

    print(f"Build succeeded: Home, Past Seminars ({len(past)}), Join Us, 404, sitemap -> dist/")


if __name__ == "__main__":
    main()
