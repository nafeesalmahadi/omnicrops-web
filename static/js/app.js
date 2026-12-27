const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const cookie = (name) => document.cookie.split("; ").find((c) => c.startsWith(name + "="))?.split("=")[1] || "";

// light or dark
$("[data-theme-switch]")?.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("theme", next); } catch (e) {}
});

// account menu closes with a click outside or with Escape
const account = $(".account");
document.addEventListener("click", (e) => { if (account?.open && !account.contains(e.target)) account.open = false; });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && account?.open) { account.open = false; $("summary", account).focus(); } });

// tabs on the result page
$$("[data-tabs]").forEach((box) => {
  const tabs = $$("[role=tab]", box);
  const show = (tab, focus) => {
    tabs.forEach((t) => { const on = t === tab; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1; $("#" + t.getAttribute("aria-controls")).classList.toggle("open", on); });
    if (focus) { tab.focus(); tab.scrollIntoView({ block: "nearest", inline: "nearest" }); }
  };
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => show(t));
    t.addEventListener("keydown", (e) => { const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (step) { e.preventDefault(); show(tabs[(i + step + tabs.length) % tabs.length], true); } });
  });
  show(tabs[0]);
});

// ask before something is deleted
$$("form[data-sure]").forEach((f) => f.addEventListener("submit", (e) => { if (!confirm(f.dataset.sure)) e.preventDefault(); }));
$$("[data-submit]").forEach((s) => s.addEventListener("change", () => s.form.submit()));
$$("[data-hide-js]").forEach((b) => { b.hidden = true; });
$("[data-print]")?.addEventListener("click", () => window.print());

$$("[data-copy]").forEach((b) => b.addEventListener("click", async () => {
  const field = $(b.dataset.copy);
  try { await navigator.clipboard.writeText(field.value); } catch (e) { field.select(); document.execCommand("copy"); }
  const old = b.textContent; b.textContent = b.dataset.tDone; setTimeout(() => { b.textContent = old; }, 2000);
}));

// reads the result aloud if the device has a voice for the language of the page
const listen = $("[data-listen]");
if (listen && "speechSynthesis" in window) {
  const lang = document.documentElement.lang, label = $("span", listen), start = label.textContent;
  const voice = () => speechSynthesis.getVoices().find((v) => v.lang.toLowerCase().startsWith(lang));
  const ready = () => { listen.hidden = !voice(); };
  ready(); speechSynthesis.addEventListener?.("voiceschanged", ready);
  const stop = () => { speechSynthesis.cancel(); label.textContent = start; };
  listen.addEventListener("click", () => {
    if (speechSynthesis.speaking) return stop();
    const lines = $$("[data-read] h1, [data-read] .verdict > p, [data-read] .notice, [data-read] .speed, [data-read] section h2, [data-read] section li, [data-read] section p:not(.no-print)").map((n) => n.textContent.trim()).filter(Boolean);
    lines.forEach((text, i) => { const u = new SpeechSynthesisUtterance(text); u.voice = voice(); u.lang = u.voice.lang; u.rate = .95; if (i === lines.length - 1) u.onend = stop; speechSynthesis.speak(u); });
    label.textContent = listen.dataset.tStop;
  });
  addEventListener("pagehide", () => speechSynthesis.cancel());
}

// important parts of the photo
const parts = $("[data-parts]");
parts?.addEventListener("click", async () => {
  const img = $("[data-photo]"), label = $("span", parts), text = $("[data-parts-text]");
  img.dataset.first ||= img.src;
  if (parts.dataset.on) { delete parts.dataset.on; img.src = img.dataset.first; label.textContent = parts.dataset.tParts; text.hidden = true; return; }
  if (!parts.dataset.ready) {
    parts.setAttribute("aria-busy", "true"); parts.disabled = true; text.hidden = false; text.textContent = parts.dataset.tWait;
    try {
      const r = await fetch(parts.dataset.parts, { method: "POST", headers: { "X-CSRFToken": cookie("csrftoken") } });
      const data = await r.json();
      if (data.error) { text.textContent = data.error; return; }
      parts.dataset.ready = data.url;
    } catch (e) { text.textContent = "Error"; return; } finally { parts.removeAttribute("aria-busy"); parts.disabled = false; }
  }
  img.src = parts.dataset.ready; parts.dataset.on = "1"; label.textContent = parts.dataset.tPhoto; text.textContent = text.dataset.tHelp; text.hidden = false;
});

// search in the library
const search = $("[data-search]");
search?.addEventListener("input", () => {
  const words = search.value.toLowerCase().split(/\s+/).filter(Boolean); let any = false;
  $$("[data-shelf]").forEach((shelf) => {
    let n = 0;
    $$("[data-item]", shelf).forEach((li) => { const hit = words.every((w) => li.dataset.item.includes(w)); li.hidden = !hit; n += hit; });
    shelf.hidden = !n; any ||= n > 0;
  });
  $("[data-nothing]").hidden = any;
});
