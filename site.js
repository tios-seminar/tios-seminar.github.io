(function () {
  function downloadICS(el) {
    const date = el.getAttribute("data-date") || "";
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return;
    const d = date.replace(/-/g, "");
    const time = el.getAttribute("data-time") || "19:30–21:00";
    const m = time.match(/(\d{2}):(\d{2})[^\d]+(\d{2}):(\d{2})/);
    const startT = m ? `${m[1]}${m[2]}00` : "193000";
    const endT = m ? `${m[3]}${m[4]}00` : "210000";
    const title = el.getAttribute("data-title") || "TIOS Seminar";
    const speaker = el.getAttribute("data-speaker") || "";
    const venue = el.getAttribute("data-venue") || "Online via Tencent Meeting";
    const meetingId = el.getAttribute("data-meeting-id") || "";
    const slug = el.getAttribute("data-slug") || date;

    const desc = [
      speaker ? `Speaker: ${speaker}` : "",
      venue,
      meetingId ? `Meeting ID: ${meetingId}` : "",
    ]
      .filter(Boolean)
      .join("\n");

    const ics = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//TIOS//Seminar//EN",
      "BEGIN:VEVENT",
      `UID:tios-${slug}@tios-seminar.github.io`,
      `DTSTART;TZID=Asia/Shanghai:${d}T${startT}`,
      `DTEND;TZID=Asia/Shanghai:${d}T${endT}`,
      `SUMMARY:TIOS: ${title}`,
      `DESCRIPTION:${desc}`,
      `LOCATION:${venue}${meetingId ? " (" + meetingId + ")" : ""}`,
      "END:VEVENT",
      "END:VCALENDAR",
    ].join("\r\n");

    const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `TIOS-${date}.ics`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  document.addEventListener("click", (e) => {
    const absBtn = e.target.closest(".abstract-toggle");
    if (absBtn) {
      const box = document.getElementById(absBtn.getAttribute("data-target"));
      if (box) box.classList.toggle("open");
      return;
    }

    const copyBtn = e.target.closest(".copy-btn");
    if (copyBtn) {
      const val = copyBtn.getAttribute("data-copy");
      if (navigator.clipboard && val) {
        navigator.clipboard.writeText(val).then(() => {
          const old = copyBtn.textContent;
          copyBtn.textContent = "Copied";
          setTimeout(() => (copyBtn.textContent = old), 1500);
        });
      }
      return;
    }

    const icsBtn = e.target.closest(".ics-btn");
    if (icsBtn) {
      downloadICS(icsBtn);
      return;
    }

    const yearBtn = e.target.closest(".year-tab");
    if (yearBtn) {
      const yr = yearBtn.getAttribute("data-year");
      document.querySelectorAll(".year-tab").forEach((b) => b.classList.toggle("active", b === yearBtn));
      document.querySelectorAll(".year-group").forEach((g) => {
        g.style.display = yr === "all" || g.getAttribute("data-year") === yr ? "" : "none";
      });
    }
  });
})();
