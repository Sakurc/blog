// 普通静态导航不会发出 astro:page-load。沿用原来的 UTC+8 起算点。
const day = 86_400_000;
const start = Date.parse("2026-12-12T00:00:00+08:00");
let timer = 0;
function refresh() {
  window.clearTimeout(timer);
  if (document.hidden) return;
  const elapsed = Date.now() - start;
  const days = String(Math.max(1, Math.floor(elapsed / day) + 1));
  for (const el of document.querySelectorAll("#site-days, .site-days")) {
    if (el.textContent !== days) el.textContent = days;
  }
  timer = window.setTimeout(refresh, day - (elapsed % day) + 10);
}
refresh();
window.addEventListener("pageshow", refresh);
document.addEventListener("visibilitychange", refresh);
document.addEventListener("astro:after-swap", refresh);
