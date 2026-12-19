# Theoretical Industrial Organization Seminar (TIOS)

Production static website repository for TIOS (`https://tios-seminar.github.io`), designed for long-term academic continuity and zero-code collaborative maintenance.

## Repository Structure

```text
tios-seminar-website/
├── data/
│   ├── site.yml            # Site copy, research scope, format, contact & channels
│   ├── seminars.yml        # ★ Edit this file to add/archive talks (auto-builds /seminars/<slug>/)
│   └── organizers.yml      # Organizing team list
├── assets/                 # Editorial stylesheet & lightweight JS (.ics, copy ID, abstract toggle)
├── scripts/build.py        # Static multi-page builder (Home, Schedule, Archive, About, /seminars/<slug>/, 404, sitemap)
├── .github/
│   ├── workflows/deploy.yml
│   ├── ISSUE_TEMPLATE/new-seminar.yml
│   └── PULL_REQUEST_TEMPLATE.md
└── CONTRIBUTING.md         # 3-minute maintenance handbook for organizers
```

## Updating Your Live Site

1. Edit `data/seminars.yml`, `data/organizers.yml`, or `data/site.yml` directly in GitHub's web editor and commit to `main`.
2. GitHub Actions rebuilds and publishes all pages (including permanent `/seminars/<slug>/` pages) within ~40 seconds.
