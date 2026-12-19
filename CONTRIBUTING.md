# TIOS Website Maintenance Handbook

## 1. Add an Upcoming Seminar
1. Open `data/seminars.yml` on GitHub and click **Edit**.
2. Add a new entry under `seminars:` with a unique `slug` (e.g. `2027-01-15`), `status: "upcoming"`, `date: "2027-01-15"`, `time`, `title`, `speaker`, `affiliation`, and meeting details.
3. Commit to `main`. GitHub Actions automatically generates `/seminars/2027-01-15/` and updates **Home** and **Schedule**.

## 2. Archive a Completed Seminar
1. In `data/seminars.yml`, change `status: "upcoming"` to `status: "past"`.
2. Optionally add `slides_url`, `recording_url`, or later `published_version` (journal, year, volume, pages, DOI).
3. Commit to `main`. Meeting links are automatically removed while `/seminars/<slug>/` remains permanently accessible.

## 3. Update Organizers or Channels
- Edit `data/organizers.yml` to add or update organizers (sorted alphabetically by surname).
- Edit `data/site.yml` to activate WeChat, Bilibili, or Xiaohongshu links—once filled in, they appear automatically on **About** and in the footer.
