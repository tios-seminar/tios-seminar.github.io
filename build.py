#!/usr/bin/env python3
"""Build static multi-page TIOS website into dist/ from YAML data files.

Generates:
  - dist/index.html                     (Home)
  - dist/schedule/index.html            (Schedule)
  - dist/archive/index.html             (Archive)
  - dist/about/index.html               (About)
  - dist/seminars/<slug>/index.html     (Independent detail page per seminar)
  - dist/404.html                       (Custom 404 page)
  - dist/sitemap.xml & dist/robots.txt  (Search-engine indexing)
"""

import datetime
import html
import shutil
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Error: PyYAML is required. Install with: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"

FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28' fill='none'%3E"
    "%3Crect width='28' height='28' rx='5' fill='%23fbfaf7'/%3E"
    "%3Cpath d='M5 23C5 13 13 5 23 5C23 15 15 23 5 23Z' stroke='%2310283d' stroke-width='2'/%3E"
    "%3Ccircle cx='14' cy='14' r='3' fill='%238c2d38'/%3E%3C/svg%3E"
)

BRAND_SVG = """<svg class="brand-icon" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M5 23C5 13 13 5 23 5C23 15 15 23 5 23Z" stroke="#10283d" stroke-width="1.8"/>
  <path d="M5 23L23 5" stroke="#10283d" stroke-width="1.2" opacity="0.55"/>
  <circle cx="14" cy="14" r="2.6" fill="#8c2d38"/>
</svg>"""

THEORY_SVG = """<svg class="theory-svg" viewBox="0 0 420 310" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Strategic best-response curves and equilibrium point">
  <!-- Subtle analytical axes -->
  <line x1="56" y1="260" x2="386" y2="260" stroke="#10283d" stroke-width="1.15" opacity="0.55" />
  <line x1="56" y1="260" x2="56" y2="26" stroke="#10283d" stroke-width="1.15" opacity="0.55" />
  <path d="M380 256.5 L387 260 L380 263.5" stroke="#10283d" stroke-width="1.1" opacity="0.55" fill="none" />
  <path d="M52.5 32 L56 25 L59.5 32" stroke="#10283d" stroke-width="1.1" opacity="0.55" fill="none" />

  <!-- Whisper-soft strategic lens region -->
  <path d="M126 116 Q178 158 242 184 Q192 140 162 96 Z" fill="#8c2d38" opacity="0.045" />

  <!-- Delicate iso-profit contours -->
  <path d="M118 62 Q186 184 288 140" stroke="#cdd3da" stroke-width="0.95" fill="none" />
  <path d="M145 52 Q206 158 306 118" stroke="#dee3e8" stroke-width="0.85" fill="none" />
  <path d="M88 214 Q184 148 224 60" stroke="#dee3e8" stroke-width="0.85" fill="none" />

  <!-- 45-degree symmetry locus -->
  <line x1="56" y1="260" x2="296" y2="46" stroke="#bcc4ce" stroke-width="0.9" stroke-dasharray="3 5" />

  <!-- Best-response curves R1 and R2 -->
  <path d="M78 72 C122 118, 178 156, 344 222" stroke="#10283d" stroke-width="1.85" stroke-linecap="round" />
  <path d="M116 246 C156 188, 198 132, 294 50" stroke="#10283d" stroke-width="1.45" opacity="0.72" stroke-linecap="round" />

  <!-- Equilibrium coordinate projections -->
  <line x1="187.5" y1="143.5" x2="187.5" y2="260" stroke="#8c2d38" stroke-width="1.1" stroke-dasharray="3.5 4" opacity="0.72" />
  <line x1="56" y1="143.5" x2="187.5" y2="143.5" stroke="#8c2d38" stroke-width="1.1" stroke-dasharray="3.5 4" opacity="0.72" />

  <!-- Equilibrium point E* -->
  <circle cx="187.5" cy="143.5" r="11" stroke="#8c2d38" stroke-width="0.95" opacity="0.25" />
  <circle cx="187.5" cy="143.5" r="4.6" fill="#8c2d38" stroke="#fbfaf7" stroke-width="1.8" />

  <!-- Monograph annotations -->
  <text x="201" y="135" fill="#8c2d38" font-family="Georgia, serif" font-style="italic" font-size="14">E*</text>
  <text x="349" y="227" fill="#10283d" font-family="Georgia, serif" font-style="italic" font-size="13" opacity="0.84">R₁</text>
  <text x="299" y="52" fill="#10283d" font-family="Georgia, serif" font-style="italic" font-size="13" opacity="0.74">R₂</text>
  <text x="182" y="279" fill="#8c2d38" font-family="Georgia, serif" font-style="italic" font-size="12.5">a₁*</text>
  <text x="31" y="148" fill="#8c2d38" font-family="Georgia, serif" font-style="italic" font-size="12.5">a₂*</text>
  <text x="376" y="279" fill="#6f7b87" font-family="Georgia, serif" font-style="italic" font-size="12.5">a₁</text>
  <text x="36" y="36" fill="#6f7b87" font-family="Georgia, serif" font-style="italic" font-size="12.5">a₂</text>
</svg>"""


def esc(val) -> str:
    return html.escape(str(val or ""))


def load_yaml(filename: str) -> dict:
    path = DATA_DIR / filename
    if not path.exists():
        sys.exit(f"Missing required data file: {path}")
    try:
        content = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        sys.exit(f"YAML syntax error in {filename}:\n{exc}")
    if not isinstance(content, dict):
        sys.exit(f"Expected top-level mapping in {filename}")
    return content


def parse_date(date_str: str):
    try:
        return datetime.date.fromisoformat(str(date_str).strip())
    except ValueError:
        return None


def fmt_full_date(date_str: str) -> str:
    d = parse_date(date_str)
    if not d:
        return str(date_str or "")
    return f"{d.strftime('%A')}, {d.day} {d.strftime('%B %Y')}"


def fmt_short_date(date_str: str) -> str:
    d = parse_date(date_str)
    if not d:
        return str(date_str or "")
    return f"{d.day} {d.strftime('%B %Y')}"


def fmt_day_month(date_str: str) -> str:
    d = parse_date(date_str)
    if not d:
        return str(date_str or "")
    return f"{d.day} {d.strftime('%B')}"


def validate_seminars(seminars: list) -> None:
    seen = set()
    for idx, s in enumerate(seminars, 1):
        for k in ("slug", "status", "year", "date", "speaker", "title"):
            if not s.get(k):
                sys.exit(f"seminars.yml entry #{idx} missing required field '{k}'")
        if s["status"] not in ("upcoming", "past"):
            sys.exit(f"seminars.yml '{s['slug']}' invalid status '{s['status']}'")
        if s["slug"] in seen:
            sys.exit(f"Duplicate seminar slug: '{s['slug']}'")
        seen.add(s["slug"])


def render_shell(site: dict, active: str, page_title: str, description: str, body_html: str, depth: int = 0) -> str:
    prefix = "../" * depth
    ch = site.get("channels") or {}
    email = (site.get("contact") or {}).get("email", "")

    footer_links = []
    if email:
        footer_links.append(f'<a href="mailto:{esc(email)}">Email</a>')
    if ch.get("wechat_url"):
        footer_links.append(f'<a href="{esc(ch["wechat_url"])}" target="_blank" rel="noopener">WeChat</a>')
    elif ch.get("wechat_name"):
        footer_links.append(f'<a href="{prefix}about/">WeChat</a>')
    if ch.get("bilibili_url"):
        footer_links.append(f'<a href="{esc(ch["bilibili_url"])}" target="_blank" rel="noopener">Bilibili</a>')
    if ch.get("xiaohongshu_url"):
        footer_links.append(f'<a href="{esc(ch["xiaohongshu_url"])}" target="_blank" rel="noopener">Xiaohongshu</a>')

    footer_links_html = '<span class="footer-sep">·</span>'.join(footer_links)

    def tab_cls(name: str) -> str:
        return "nav-tab active" if active == name else "nav-tab"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta property="og:title" content="{esc(page_title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="website" />
  <link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}" />
  <link rel="stylesheet" href="{prefix}assets/style.css" />
</head>
<body>
  <header class="site-header">
    <div class="wrap nav-bar">
      <a class="brand" href="{prefix}">
        {BRAND_SVG}
        <span class="brand-word">{esc(site.get("short_name", "TIOS"))}</span>
      </a>
      <nav class="nav-tabs" aria-label="Main navigation">
        <a class="{tab_cls('home')}" href="{prefix}">Home</a>
        <a class="{tab_cls('schedule')}" href="{prefix}schedule/">Schedule</a>
        <a class="{tab_cls('archive')}" href="{prefix}archive/">Archive</a>
        <a class="{tab_cls('about')}" href="{prefix}about/">About</a>
      </nav>
    </div>
  </header>

  {body_html}

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <span class="footer-brand">{esc(site.get("short_name", "TIOS"))} · {esc(site.get("title", ""))}</span>
      <div class="footer-links">
        <span>© {esc(site.get("copyright_year", "2026"))} {esc(site.get("short_name", "TIOS"))}</span>
        {f'<span class="footer-sep">·</span>{footer_links_html}' if footer_links_html else ''}
      </div>
    </div>
  </footer>

  <script src="{prefix}assets/site.js"></script>
</body>
</html>
"""


def ics_button_html(s: dict, label: str = "Add to calendar", cls: str = "text-btn ics-btn") -> str:
    if not parse_date(s.get("date", "")):
        return ""
    return (
        f'<button class="{cls}" '
        f'data-slug="{esc(s["slug"])}" '
        f'data-date="{esc(s["date"])}" '
        f'data-time="{esc(s.get("time", ""))}" '
        f'data-title="{esc(s["title"])}" '
        f'data-speaker="{esc(s["speaker"])}" '
        f'data-venue="{esc(s.get("venue", "Online via Tencent Meeting"))}" '
        f'data-meeting-id="{esc(s.get("meeting_id", ""))}">{label}</button>'
    )


def render_seminar_row(s: dict, is_upcoming: bool, prefix: str) -> str:
    detail_href = f"{prefix}seminars/{esc(s['slug'])}/"
    speaker_html = (
        f'<a href="{esc(s["speaker_url"])}" target="_blank" rel="noopener"><strong>{esc(s["speaker"])}</strong></a>'
        if s.get("speaker_url")
        else f'<strong>{esc(s["speaker"])}</strong>'
    )
    affil_html = f'<span class="entry-affil"> · {esc(s["affiliation"])}</span>' if s.get("affiliation") else ""
    coauthors_html = f'<p class="entry-sub"><em>Joint work with {esc(s["coauthors"])}</em></p>' if s.get("coauthors") else ""
    disc_aff = f" ({esc(s['discussant_affiliation'])})" if s.get("discussant_affiliation") else ""
    disc_html = f'<p class="entry-sub">Discussant: {esc(s["discussant"])}{disc_aff}</p>' if s.get("discussant") else ""

    meeting_html = ""
    if is_upcoming:
        parts = [esc(s.get("venue") or "Online via Tencent Meeting")]
        if s.get("meeting_id"):
            parts.append(f'Meeting ID: <span class="meeting-code">{esc(s["meeting_id"])}</span>')
        elif not s.get("meeting_url"):
            parts.append("Meeting link forthcoming.")
        extras = []
        if s.get("meeting_id"):
            extras.append(f'<button class="text-btn copy-btn" data-copy="{esc(s["meeting_id"])}">Copy</button>')
        if s.get("meeting_url"):
            extras.append(f'<a class="accent-link" href="{esc(s["meeting_url"])}" target="_blank" rel="noopener">Join meeting</a>')
        meeting_html = f'<div class="meeting-line"><span>{" · ".join(parts)}</span>{"".join(extras)}</div>'

    links = [f'<span class="action-item"><a href="{detail_href}">Seminar details</a></span>']
    if s.get("abstract"):
        links.append(f'<span class="action-item"><button class="text-btn abstract-toggle" data-target="abs-{esc(s["slug"])}">Abstract</button></span>')
    if s.get("paper_url"):
        links.append(f'<span class="action-item"><a href="{esc(s["paper_url"])}" target="_blank" rel="noopener">Working paper</a></span>')
    if s.get("slides_url"):
        links.append(f'<span class="action-item"><a href="{esc(s["slides_url"])}" target="_blank" rel="noopener">Slides</a></span>')
    if not is_upcoming and s.get("recording_url"):
        links.append(f'<span class="action-item"><a href="{esc(s["recording_url"])}" target="_blank" rel="noopener">Recording</a></span>')
    if is_upcoming and parse_date(s.get("date", "")):
        links.append(f'<span class="action-item">{ics_button_html(s)}</span>')

    pub_html = ""
    pub = s.get("published_version") or {}
    if not is_upcoming and pub.get("journal"):
        cite = ", ".join(filter(None, [pub.get("journal"), str(pub.get("year") or ""), str(pub.get("volume") or ""), str(pub.get("pages") or "")]))
        doi_link = f' · <a href="{esc(pub["doi"])}" target="_blank" rel="noopener">DOI</a>' if pub.get("doi") else ""
        pub_html = f'<p class="entry-sub">Published version: <em>{esc(cite)}</em>{doi_link}</p>'

    date_display = fmt_full_date(s["date"]) if is_upcoming else fmt_day_month(s["date"])
    time_html = f'<span class="date-time">{esc(s["time"])}</span>' if (is_upcoming and s.get("time")) else ""

    return f"""<article class="entry-row">
      <div class="date-col">
        <span class="date-main">{esc(date_display)}</span>
        {time_html}
      </div>
      <div>
        <h3 class="entry-title"><a href="{detail_href}">{esc(s["title"])}</a></h3>
        <p class="entry-speaker">{speaker_html}{affil_html}</p>
        {coauthors_html}
        {disc_html}
        {pub_html}
        {meeting_html}
        <div class="action-links">{"".join(links)}</div>
        {f'<div class="abstract-drawer" id="abs-{esc(s["slug"])}">{esc(s["abstract"])}</div>' if s.get("abstract") else ''}
      </div>
    </article>"""


def build_home_body(site: dict, upcoming: list) -> str:
    if upcoming:
        n = upcoming[0]
        detail_href = f"seminars/{esc(n['slug'])}/"
        speaker_line = f'<strong>{esc(n["speaker"])}</strong>'
        if n.get("affiliation"):
            speaker_line += f' · {esc(n["affiliation"])}'
        co_line = f'<p class="next-meta"><em>Joint work with {esc(n["coauthors"])}</em></p>' if n.get("coauthors") else ""
        disc_aff = f" ({esc(n['discussant_affiliation'])})" if n.get("discussant_affiliation") else ""
        disc_line = f'<p class="next-meta">Discussant: {esc(n["discussant"])}{disc_aff}</p>' if n.get("discussant") else ""
        venue_note = esc(n.get("venue") or "Online via Tencent Meeting")
        if not n.get("meeting_url") and not n.get("meeting_id"):
            venue_note += " · Meeting link forthcoming."
        ics_html = ics_button_html(n, "Add to calendar", "text-btn ics-btn")
        next_block = f"""<div class="next-row">
          <div class="date-col">
            <span class="date-main">{esc(fmt_full_date(n["date"]))}</span>
            <span class="date-time">{esc(n.get("time", ""))} Beijing Time (UTC+8)</span>
          </div>
          <div>
            <h3 class="next-title"><a href="{detail_href}">{esc(n["title"])}</a></h3>
            <p class="next-meta">{speaker_line}</p>
            {co_line}
            {disc_line}
            <p class="next-meta">{venue_note}</p>
          </div>
          <div class="next-cta-col">
            <a class="btn-navy" href="{detail_href}">Seminar details</a>
            {ics_html}
          </div>
        </div>"""
    else:
        next_block = '<p class="empty-note">Upcoming seminars will be announced shortly.</p>'

    # Upcoming mini-table (only shown when >1 upcoming seminar exists)
    more_upcoming = upcoming[1:4]
    more_html = ""
    if more_upcoming:
        rows = []
        for s in more_upcoming:
            sp = esc(s["speaker"]) + (f' · {esc(s["affiliation"])}' if s.get("affiliation") else "")
            rows.append(
                f'<tr><td class="mini-date">{esc(fmt_short_date(s["date"]))}</td>'
                f'<td>{sp}</td>'
                f'<td><a href="seminars/{esc(s["slug"])}/">{esc(s["title"])}</a></td></tr>'
            )
        more_html = f"""<div class="upcoming-sub">
          <h3>Upcoming seminars</h3>
          <table class="mini-table"><tbody>{"".join(rows)}</tbody></table>
        </div>"""

    scope = site.get("research_scope") or {}
    topics = scope.get("topics") or []
    fmt = site.get("seminar_format") or {}

    return f"""
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <span class="hero-eyebrow">{esc(site.get("eyebrow", "Working Paper Series"))}</span>
        <h1>{esc(site.get("title", ""))}</h1>
        <p class="hero-lead">{esc(site.get("lead", ""))}</p>
      </div>
      <figure class="hero-figure">
        {THEORY_SVG}
        <figcaption class="figure-caption">Strategic best responses and equilibrium</figcaption>
      </figure>
    </div>
  </section>

  <section class="next-band">
    <div class="wrap">
      <div class="band-head">
        <h2>Next seminar</h2>
        <a class="accent-link" href="schedule/">Full schedule</a>
      </div>
      {next_block}
      {more_html}
    </div>
  </section>

  <section class="home-overview">
    <div class="wrap overview-grid">
      <div>
        <span class="eyebrow-small">Research scope</span>
        <h2 class="section-title">Topics of interest</h2>
        <p class="prose-text">{esc(scope.get("intro", ""))}</p>
        <ul class="topic-list">
          {"".join(f"<li>{esc(t)}</li>" for t in topics)}
        </ul>
      </div>
      <div>
        <span class="eyebrow-small">Seminar format</span>
        <h2 class="section-title">How sessions work</h2>
        <ul class="spec-list">
          <li><span class="spec-label">Presentation</span>{esc(fmt.get("presentation", ""))}</li>
          <li><span class="spec-label">Duration</span>{esc(fmt.get("duration", ""))}</li>
          <li><span class="spec-label">Venue</span>{esc(fmt.get("venue", ""))}</li>
          <li><span class="spec-label">Recordings</span>{esc(fmt.get("recordings", ""))}</li>
        </ul>
      </div>
    </div>
  </section>
"""


def build_schedule_body(upcoming: list) -> str:
    by_year = defaultdict(list)
    for s in upcoming:
        by_year[str(s["year"])].append(s)
    groups_html = []
    for yr in sorted(by_year.keys()):
        rows = "".join(render_seminar_row(s, True, "../") for s in by_year[yr])
        groups_html.append(f'<div class="year-group"><h2 class="year-heading">{esc(yr)}</h2>{rows}</div>')
    content = "".join(groups_html) if groups_html else '<p class="empty-note">Upcoming seminars will be announced shortly.</p>'
    return f"""
  <section class="page-header">
    <div class="wrap">
      <h1>Seminar Schedule</h1>
      <p>All times are shown in Beijing Time (UTC+8). Seminars are held online via Tencent Meeting and are open to all interested researchers and students.</p>
    </div>
  </section>
  <main class="page-body">
    <div class="wrap">
      {content}
    </div>
  </main>
"""


def build_archive_body(site: dict, past: list) -> str:
    by_year = defaultdict(list)
    for s in past:
        by_year[str(s["year"])].append(s)
    years = sorted(by_year.keys(), reverse=True)

    year_tabs = ""
    if len(years) > 1:
        btns = ['<button class="year-tab active" data-year="all">All</button>'] + [
            f'<button class="year-tab" data-year="{esc(y)}">{esc(y)}</button>' for y in years
        ]
        year_tabs = f'<div class="year-tabs">{"".join(btns)}</div>'

    bilibili_url = (site.get("channels") or {}).get("bilibili_url", "")
    bar_html = ""
    if bilibili_url:
        bar_html = (
            '<div class="archive-bar">'
            '<span>Authorized session recordings are archived on Bilibili.</span>'
            f'<a class="accent-link" href="{esc(bilibili_url)}" target="_blank" rel="noopener">Bilibili channel →</a>'
            '</div>'
        )

    if past:
        groups_html = []
        for yr in years:
            rows = "".join(render_seminar_row(s, False, "../") for s in by_year[yr])
            groups_html.append(f'<div class="year-group" data-year="{esc(yr)}"><h2 class="year-heading">{esc(yr)}</h2>{rows}</div>')
        content = "".join(groups_html)
    else:
        content = '<p class="empty-note">The archive will be updated following the first seminar.</p>'

    return f"""
  <section class="page-header">
    <div class="wrap page-header-inner">
      <div>
        <h1>Seminar Archive</h1>
        <p>Past seminars are listed in reverse chronological order. Papers, slides, and recordings are shared with the authors’ permission.</p>
      </div>
      {year_tabs}
    </div>
  </section>
  <main class="page-body">
    <div class="wrap">
      {bar_html}
      {content}
    </div>
  </main>
"""


def build_about_body(site: dict, organizers: list) -> str:
    if organizers:
        org_items = []
        for o in organizers:
            name_html = (
                f'<a href="{esc(o["url"])}" target="_blank" rel="noopener">{esc(o["name"])}</a>'
                if o.get("url")
                else esc(o["name"])
            )
            org_items.append(
                f'<div><span class="org-name">{name_html}</span>'
                f'<span class="org-affil">{esc(o.get("affiliation", ""))}</span></div>'
            )
        org_html = f'<div class="org-columns">{"".join(org_items)}</div>'
    else:
        org_html = '<p class="empty-note">Organizers list forthcoming.</p>'

    pres = site.get("presenting") or {}
    email = (site.get("contact") or {}).get("email", "")
    subj = pres.get("email_subject", "TIOS Presentation Proposal").replace(" ", "%20")
    mailto = f"mailto:{esc(email)}?subject={subj}"

    ch = site.get("channels") or {}
    ch_rows = [
        f'<li><div class="ch-top"><strong>Email</strong>'
        f'<a href="mailto:{esc(email)}" style="font-family:var(--font-mono);font-size:0.86rem;">{esc(email)}</a></div></li>'
    ]
    if ch.get("wechat_name") or ch.get("wechat_url"):
        val = (
            f'<a href="{esc(ch["wechat_url"])}" target="_blank" rel="noopener">{esc(ch.get("wechat_name") or "WeChat")}</a>'
            if ch.get("wechat_url")
            else esc(ch["wechat_name"])
        )
        ch_rows.append(f'<li><div class="ch-top"><strong>WeChat</strong><span>{val}</span></div><p class="ch-sub">{esc(ch.get("wechat_note", ""))}</p></li>')
    if ch.get("bilibili_url"):
        ch_rows.append(f'<li><div class="ch-top"><strong>Bilibili</strong><a class="accent-link" href="{esc(ch["bilibili_url"])}" target="_blank" rel="noopener">Channel →</a></div><p class="ch-sub">{esc(ch.get("bilibili_note", ""))}</p></li>')
    if ch.get("xiaohongshu_url"):
        ch_rows.append(f'<li><div class="ch-top"><strong>Xiaohongshu</strong><a class="accent-link" href="{esc(ch["xiaohongshu_url"])}" target="_blank" rel="noopener">Profile →</a></div><p class="ch-sub">{esc(ch.get("xiaohongshu_note", ""))}</p></li>')

    return f"""
  <section class="page-header">
    <div class="wrap">
      <h1>About</h1>
      <p>Organizers, presenting at TIOS, and contact information.</p>
    </div>
  </section>
  <main class="page-body">
    <div class="wrap">
      <section class="about-section">
        <span class="eyebrow-small">Organizers</span>
        <h2 class="section-title">Organizing team</h2>
        {org_html}
      </section>

      <section class="about-section about-two-col">
        <div>
          <span class="eyebrow-small">Presenting at TIOS</span>
          <h2 class="section-title">Propose a working paper</h2>
          {"".join(f'<p class="prose-text">{esc(p)}</p>' for p in (pres.get("paragraphs") or []))}
          <ul class="clean-ul">
            {"".join(f'<li>{esc(i)}</li>' for i in (pres.get("items") or []))}
          </ul>
          <a class="btn-navy" href="{mailto}">{esc(pres.get("cta_label", "Propose a presentation"))}</a>
        </div>

        <div>
          <span class="eyebrow-small">Contact &amp; channels</span>
          <h2 class="section-title">Get in touch</h2>
          <ul class="channel-table">
            {"".join(ch_rows)}
          </ul>
        </div>
      </section>
    </div>
  </main>
"""


def build_detail_body(s: dict) -> str:
    is_upcoming = s["status"] == "upcoming"
    back_href = "../../schedule/" if is_upcoming else "../../archive/"
    back_label = "Schedule" if is_upcoming else "Archive"

    speaker_html = (
        f'<a href="{esc(s["speaker_url"])}" target="_blank" rel="noopener"><strong>{esc(s["speaker"])}</strong></a>'
        if s.get("speaker_url")
        else f'<strong>{esc(s["speaker"])}</strong>'
    )
    if s.get("affiliation"):
        speaker_html += f' · <span class="entry-affil">{esc(s["affiliation"])}</span>'

    meta_rows = [
        f'<tr><th>Date</th><td>{esc(fmt_full_date(s["date"]))}</td></tr>',
        f'<tr><th>Time</th><td>{esc(s.get("time", ""))} Beijing Time (UTC+8)</td></tr>',
        f'<tr><th>Venue</th><td>{esc(s.get("venue") or "Online via Tencent Meeting")}</td></tr>',
    ]
    if is_upcoming and s.get("meeting_id"):
        meta_rows.append(
            f'<tr><th>Meeting ID</th><td><span class="meeting-code">{esc(s["meeting_id"])}</span> '
            f'<button class="text-btn copy-btn" data-copy="{esc(s["meeting_id"])}">Copy</button></td></tr>'
        )
    if s.get("discussant"):
        da = f" ({esc(s['discussant_affiliation'])})" if s.get("discussant_affiliation") else ""
        meta_rows.append(f'<tr><th>Discussant</th><td>{esc(s["discussant"])}{da}</td></tr>')

    actions = []
    if is_upcoming:
        if s.get("meeting_url"):
            actions.append(f'<a class="btn-navy" href="{esc(s["meeting_url"])}" target="_blank" rel="noopener">Join meeting</a>')
        else:
            actions.append('<span style="font-size:0.88rem;color:var(--ink-muted);">Meeting link forthcoming.</span>')
        if parse_date(s.get("date", "")):
            actions.append(ics_button_html(s, "Add to calendar", "btn-outline ics-btn"))

    sections = []
    if s.get("abstract"):
        sections.append(f'<section class="detail-section"><h2>Abstract</h2><p class="prose-text">{esc(s["abstract"])}</p></section>')

    mats = []
    if s.get("paper_url"):
        mats.append(f'<a class="btn-outline" href="{esc(s["paper_url"])}" target="_blank" rel="noopener">Working paper</a>')
    if s.get("slides_url"):
        mats.append(f'<a class="btn-outline" href="{esc(s["slides_url"])}" target="_blank" rel="noopener">Slides</a>')
    if s.get("recording_url"):
        mats.append(f'<a class="btn-outline" href="{esc(s["recording_url"])}" target="_blank" rel="noopener">Recording</a>')
    if mats:
        sections.append(f'<section class="detail-section"><h2>Paper and slides</h2><div class="detail-actions">{"".join(mats)}</div></section>')

    pub = s.get("published_version") or {}
    if pub.get("journal"):
        cite = ", ".join(filter(None, [pub.get("journal"), str(pub.get("year") or ""), str(pub.get("volume") or ""), str(pub.get("pages") or "")]))
        doi_html = f'<br /><a class="accent-link" href="{esc(pub["doi"])}" target="_blank" rel="noopener">{esc(pub["doi"])}</a>' if pub.get("doi") else ""
        sections.append(f'<section class="detail-section"><h2>Published version</h2><div class="published-box"><em>{esc(cite)}</em>{doi_html}</div></section>')

    if s.get("speaker_bio") or s.get("speaker_url"):
        bio_p = f'<p class="prose-text">{esc(s["speaker_bio"])}</p>' if s.get("speaker_bio") else ""
        web_p = f'<p><a class="accent-link" href="{esc(s["speaker_url"])}" target="_blank" rel="noopener">Personal Website →</a></p>' if s.get("speaker_url") else ""
        sections.append(f'<section class="detail-section"><h2>About the speaker</h2>{bio_p}{web_p}</section>')

    return f"""
  <section class="page-header">
    <div class="wrap detail-wrap">
      <div class="breadcrumb"><a href="{back_href}">{back_label}</a> / {esc(fmt_short_date(s["date"]))}</div>
      <h1>{esc(s["title"])}</h1>
      <p class="detail-speaker">{speaker_html}</p>
      {f'<p class="detail-coauthors">Joint work with {esc(s["coauthors"])}</p>' if s.get("coauthors") else ''}
    </div>
  </section>
  <main class="page-body">
    <div class="wrap detail-wrap">
      <table class="detail-meta-table">
        <tbody>{"".join(meta_rows)}</tbody>
      </table>
      {f'<div class="detail-actions">{"".join(actions)}</div>' if actions else ''}
      {"".join(sections)}
    </div>
  </main>
"""


def build_404_body() -> str:
    return """
  <section class="page-header">
    <div class="wrap">
      <h1>Page not found</h1>
      <p>The page you requested could not be found.</p>
    </div>
  </section>
  <main class="page-body">
    <div class="wrap">
      <div class="detail-actions">
        <a class="btn-navy" href="/">Return to Home</a>
        <a class="btn-outline" href="/schedule/">View Schedule</a>
      </div>
    </div>
  </main>
"""


def build() -> None:
    site = load_yaml("site.yml")
    seminars = load_yaml("seminars.yml").get("seminars") or []
    organizers = load_yaml("organizers.yml").get("organizers") or []
    validate_seminars(seminars)

    upcoming = sorted([s for s in seminars if s["status"] == "upcoming"], key=lambda x: str(x["date"]))
    past = sorted([s for s in seminars if s["status"] == "past"], key=lambda x: str(x["date"]), reverse=True)

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")

    cname = ROOT / "CNAME"
    if cname.exists():
        shutil.copy2(cname, DIST_DIR / "CNAME")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Pages
    (DIST_DIR / "index.html").write_text(
        render_shell(site, "home", f'{site["short_name"]} — {site["title"]}', site.get("lead", ""), build_home_body(site, upcoming), depth=0),
        encoding="utf-8",
    )

    (DIST_DIR / "schedule").mkdir()
    (DIST_DIR / "schedule" / "index.html").write_text(
        render_shell(site, "schedule", f'Schedule — {site["short_name"]}', "Seminar Schedule", build_schedule_body(upcoming), depth=1),
        encoding="utf-8",
    )

    (DIST_DIR / "archive").mkdir()
    (DIST_DIR / "archive" / "index.html").write_text(
        render_shell(site, "archive", f'Archive — {site["short_name"]}', "Seminar Archive", build_archive_body(site, past), depth=1),
        encoding="utf-8",
    )

    (DIST_DIR / "about").mkdir()
    (DIST_DIR / "about" / "index.html").write_text(
        render_shell(site, "about", f'About — {site["short_name"]}', "About TIOS", build_about_body(site, organizers), depth=1),
        encoding="utf-8",
    )

    for s in seminars:
        s_dir = DIST_DIR / "seminars" / s["slug"]
        s_dir.mkdir(parents=True, exist_ok=True)
        active = "schedule" if s["status"] == "upcoming" else "archive"
        (s_dir / "index.html").write_text(
            render_shell(site, active, f'{s["title"]} — {site["short_name"]}', f'{s["speaker"]} · {fmt_full_date(s["date"])}', build_detail_body(s), depth=2),
            encoding="utf-8",
        )

    # Custom 404
    (DIST_DIR / "404.html").write_text(
        render_shell(site, "", f'Page Not Found — {site["short_name"]}', "Page not found", build_404_body(), depth=0),
        encoding="utf-8",
    )

    # Sitemap & robots.txt for Google / Scholar indexing
    base_url = str(site.get("site_url", "https://tios-seminar.github.io")).rstrip("/")
    urls = [f"{base_url}/", f"{base_url}/schedule/", f"{base_url}/archive/", f"{base_url}/about/"]
    urls += [f"{base_url}/seminars/{s['slug']}/" for s in seminars]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{esc(u)}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8")

    print(f"Build succeeded: Home, Schedule, Archive, About, 404, sitemap + {len(seminars)} seminar page(s) -> dist/")


if __name__ == "__main__":
    build()
