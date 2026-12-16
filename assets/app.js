(function () {
  const dataEl = document.getElementById("tios-data");
  if (!dataEl) return;
  const DATA = JSON.parse(dataEl.textContent);

  const I18N = {
    en: {
      nav_upcoming: "Upcoming",
      nav_archive: "Archive",
      nav_organizers: "Organizers",
      nav_participate: "Participate",
      lang_toggle: "中文",
      fact_platform: "Venue",
      fact_format: "Format",
      fact_cadence: "Series",
      kicker_upcoming: "Schedule",
      upcoming_title: "Upcoming Seminars",
      kicker_archive: "Repository",
      archive_title: "Past Seminars",
      kicker_organizers: "Committee",
      organizers_title: "Organizers",
      kicker_participate: "Community",
      participate_title: "Participate & Follow",
      all_years: "All",
      badge_upcoming: "Upcoming",
      empty_upcoming: "Upcoming seminars will be announced soon.",
      empty_archive: "No archived seminars yet.",
      coauthors: "with",
      discussant: "Discussant",
      meeting_id: "Meeting ID",
      copy: "Copy ID",
      copied: "Copied",
      join_link: "Join / Register",
      abstract: "Abstract",
      paper: "Working Paper",
      slides: "Slides",
      video: "Recording (Bilibili)",
      submit_heading: "Present Your Working Paper",
      submit_desc:
        "We welcome unpublished working papers in theoretical industrial organization and related microeconomic theory.",
      submit_btn: "Submit a Paper / Contact",
      channels_heading: "Official Channels",
      wechat_label: "WeChat Official Account",
      bilibili_label: "Bilibili Channel",
      xhs_label: "Xiaohongshu",
      coming_soon: "Coming soon",
    },
    zh: {
      nav_upcoming: "近期预告",
      nav_archive: "往期归档",
      nav_organizers: "组织团队",
      nav_participate: "参与与关注",
      lang_toggle: "English",
      fact_platform: "会议形式",
      fact_format: "时间安排",
      fact_cadence: "系列定位",
      kicker_upcoming: "Schedule",
      upcoming_title: "近期预告",
      kicker_archive: "Archive",
      archive_title: "往期归档",
      kicker_organizers: "Committee",
      organizers_title: "组织团队",
      kicker_participate: "Community",
      participate_title: "参与、自荐与关注",
      all_years: "全部年份",
      badge_upcoming: "近期预告",
      empty_upcoming: "近期暂无已公布的汇报，敬请期待。",
      empty_archive: "暂无往期归档记录。",
      coauthors: "合作者：",
      discussant: "特邀点评人",
      meeting_id: "会议号",
      copy: "复制会议号",
      copied: "已复制",
      join_link: "参会 / 报名",
      abstract: "论文摘要",
      paper: "工作论文",
      slides: "汇报 Slides",
      video: "B站回放",
      submit_heading: "工作论文自荐汇报",
      submit_desc:
        "欢迎产业组织理论及相关微观理论方向的学者与博士生自荐汇报最新工作论文。",
      submit_btn: "提交汇报意向 / 联系组织者",
      channels_heading: "官方发布渠道",
      wechat_label: "微信公众号",
      bilibili_label: "B站回放频道",
      xhs_label: "小红书",
      coming_soon: "筹备中",
    },
  };

  let currentLang = localStorage.getItem("tios_lang") || "en";
  if (!I18N[currentLang]) currentLang = "en";
  let selectedYear = "all";

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderSeminarRow(item, isUpcoming) {
    const t = I18N[currentLang];
    const speakerHtml = item.speaker_url
      ? `<a href="${esc(item.speaker_url)}" target="_blank" rel="noopener"><strong>${esc(item.speaker)}</strong></a>`
      : `<strong>${esc(item.speaker)}</strong>`;

    const coauthorsHtml = item.coauthors
      ? `<p class="seminar-meta-line">${t.coauthors} ${esc(item.coauthors)}</p>`
      : "";

    const discussantHtml = item.discussant
      ? `<p class="seminar-meta-line"><strong>${t.discussant}:</strong> ${esc(item.discussant)}${
          item.discussant_affiliation ? ` (${esc(item.discussant_affiliation)})` : ""
        }</p>`
      : "";

    let meetingHtml = "";
    if (isUpcoming && (item.meeting_id || item.meeting_url)) {
      meetingHtml = `<div class="meeting-bar">
        <span><strong>${esc(item.meeting_platform || "Online")}:</strong> ${
          item.meeting_id ? `${t.meeting_id} <code>${esc(item.meeting_id)}</code>` : ""
        }</span>
        ${
          item.meeting_id
            ? `<button class="btn-subtle copy-btn" data-copy="${esc(item.meeting_id)}">${t.copy}</button>`
            : ""
        }
        ${
          item.meeting_url
            ? `<a class="btn-primary" href="${esc(item.meeting_url)}" target="_blank" rel="noopener">${t.join_link}</a>`
            : ""
        }
      </div>`;
    }

    const actions = [];
    if (item.abstract) {
      actions.push(
        `<button class="btn-subtle abstract-toggle" data-target="abs-${esc(item.id)}">${t.abstract}</button>`
      );
    }
    if (item.paper_url) {
      actions.push(
        `<a class="btn-subtle" href="${esc(item.paper_url)}" target="_blank" rel="noopener">${t.paper}</a>`
      );
    }
    if (item.slides_url) {
      actions.push(
        `<a class="btn-subtle" href="${esc(item.slides_url)}" target="_blank" rel="noopener">${t.slides}</a>`
      );
    }
    if (item.bilibili_url) {
      actions.push(
        `<a class="btn-subtle" href="${esc(item.bilibili_url)}" target="_blank" rel="noopener">${t.video}</a>`
      );
    }

    return `<article class="seminar-row ${isUpcoming ? "" : "archive-row"}">
      <div class="seminar-date-col">
        <span class="date-main">${esc(item.date)}</span>
        ${item.time_bjt ? `<span class="date-time">${esc(item.time_bjt)}</span>` : ""}
        ${isUpcoming ? `<span class="status-tag">${t.badge_upcoming}</span>` : ""}
      </div>
      <div>
        <h3 class="seminar-title">${esc(item.title)}</h3>
        <p class="seminar-speaker">${speakerHtml}${
          item.affiliation ? ` · ${esc(item.affiliation)}` : ""
        }</p>
        ${coauthorsHtml}
        ${discussantHtml}
        ${meetingHtml}
        ${actions.length ? `<div class="seminar-actions">${actions.join("")}</div>` : ""}
        ${
          item.abstract
            ? `<div class="abstract-box" id="abs-${esc(item.id)}">${esc(item.abstract)}</div>`
            : ""
        }
      </div>
    </article>`;
  }

  function render() {
    const t = I18N[currentLang];
    const site = DATA.site;
    const seminars = DATA.seminars || [];
    const organizers = DATA.organizers || [];

    document.documentElement.lang = currentLang === "zh" ? "zh-CN" : "en";
    document.title = site.title[currentLang] || site.short_name;

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (t[key]) el.textContent = t[key];
    });

    document.getElementById("hero-kicker").textContent = site.short_name + " · ONLINE SEMINAR SERIES";
    document.getElementById("hero-title").textContent = site.title[currentLang];
    document.getElementById("hero-subtitle").textContent = site.subtitle[currentLang];
    document.getElementById("hero-about").textContent = site.about[currentLang];

    const qf = site.quick_facts || {};
    document.getElementById("fact-platform-val").textContent =
      (qf.platform && qf.platform[currentLang]) || "";
    document.getElementById("fact-format-val").textContent =
      (qf.format && qf.format[currentLang]) || "";
    document.getElementById("fact-cadence-val").textContent =
      (qf.cadence && qf.cadence[currentLang]) || "";

    document.getElementById("footer-text").textContent = site.footer[currentLang];

    const upcoming = seminars
      .filter((s) => s.status === "upcoming")
      .sort((a, b) => String(a.date).localeCompare(String(b.date)));
    document.getElementById("upcoming-list").innerHTML = upcoming.length
      ? upcoming.map((s) => renderSeminarRow(s, true)).join("")
      : `<div class="empty-state">${t.empty_upcoming}</div>`;

    const past = seminars
      .filter((s) => s.status !== "upcoming")
      .sort((a, b) => String(b.date).localeCompare(String(a.date)));
    const years = Array.from(new Set(past.map((s) => String(s.year || "")))).filter(Boolean);
    years.sort((a, b) => b.localeCompare(a));

    const tabsEl = document.getElementById("year-tabs");
    if (years.length > 1) {
      tabsEl.innerHTML =
        `<button class="year-tab ${selectedYear === "all" ? "active" : ""}" data-year="all">${t.all_years}</button>` +
        years
          .map(
            (y) =>
              `<button class="year-tab ${selectedYear === y ? "active" : ""}" data-year="${esc(y)}">${esc(y)}</button>`
          )
          .join("");
    } else {
      tabsEl.innerHTML = "";
    }

    const filteredPast =
      selectedYear === "all" ? past : past.filter((s) => String(s.year) === selectedYear);
    document.getElementById("archive-list").innerHTML = filteredPast.length
      ? filteredPast.map((s) => renderSeminarRow(s, false)).join("")
      : `<div class="empty-state">${t.empty_archive}</div>`;

    document.getElementById("organizers-list").innerHTML = organizers
      .map((o) => {
        const nameHtml = o.url
          ? `<a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(o.name)}</a>`
          : esc(o.name);
        return `<div class="organizer-card">
          <h3>${nameHtml}</h3>
          <p>${esc(o.affiliation)}</p>
          ${o.role && o.role[currentLang] ? `<p class="organizer-role">${esc(o.role[currentLang])}</p>` : ""}
        </div>`;
      })
      .join("");

    const contact = site.contact || {};
    const channels = site.channels || {};
    const submitHref = contact.submission_url
      ? contact.submission_url
      : `mailto:${contact.email || ""}`;
    document.getElementById("participate-grid").innerHTML = `
      <div class="panel-card">
        <h3>${t.submit_heading}</h3>
        <p>${t.submit_desc}</p>
        ${contact.email ? `<p style="margin-top:0.65rem;">Email: <code>${esc(contact.email)}</code></p>` : ""}
        <p style="margin-top:1rem;">
          <a class="btn-primary" href="${esc(submitHref)}" ${
            contact.submission_url ? 'target="_blank" rel="noopener"' : ""
          }>${t.submit_btn}</a>
        </p>
      </div>
      <div class="panel-card">
        <h3>${t.channels_heading}</h3>
        <ul class="channel-list">
          <li>
            <strong>${t.wechat_label}:</strong> ${esc(channels.wechat_name || t.coming_soon)}<br />
            <span style="font-size:0.84rem;color:var(--ink-muted);">${esc(
              currentLang === "zh" ? channels.wechat_note_zh : channels.wechat_note_en
            )}</span>
          </li>
          <li>
            <strong>${t.bilibili_label}:</strong> ${
              channels.bilibili_url
                ? `<a href="${esc(channels.bilibili_url)}" target="_blank" rel="noopener">${esc(channels.bilibili_url)}</a>`
                : t.coming_soon
            }
          </li>
          <li>
            <strong>${t.xhs_label}:</strong> ${
              channels.xiaohongshu_url
                ? `<a href="${esc(channels.xiaohongshu_url)}" target="_blank" rel="noopener">${esc(channels.xiaohongshu_url)}</a>`
                : t.coming_soon
            }
          </li>
        </ul>
      </div>
    `;
  }

  document.addEventListener("click", (e) => {
    if (e.target.id === "lang-toggle") {
      currentLang = currentLang === "en" ? "zh" : "en";
      localStorage.setItem("tios_lang", currentLang);
      render();
      return;
    }

    if (e.target.classList.contains("year-tab")) {
      selectedYear = e.target.getAttribute("data-year");
      render();
      return;
    }

    if (e.target.classList.contains("abstract-toggle")) {
      const box = document.getElementById(e.target.getAttribute("data-target"));
      if (box) box.classList.toggle("open");
      return;
    }

    if (e.target.classList.contains("copy-btn")) {
      const text = e.target.getAttribute("data-copy");
      if (navigator.clipboard && text) {
        navigator.clipboard.writeText(text).then(() => {
          const old = e.target.textContent;
          e.target.textContent = I18N[currentLang].copied;
          setTimeout(() => (e.target.textContent = old), 1500);
        });
      }
    }
  });

  render();
})();
