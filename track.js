/* Mainfront demo-open tracker. Logs one row per page load to Jaxson's Google Sheet.
   Skips: Jaxson's own devices (any device that has opened /opens/), bots, and the dashboard itself. */
(function () {
  var ENDPOINT = "https://script.google.com/macros/s/AKfycbzOJwObKAJwxlEugSgV529NqdpAemB-sy6CfIapE_ilLRu_Sr-3ZyQxSPdxPmwU4xtp/exec";
  window.MF_ENDPOINT = ENDPOINT;
  try {
    var path = location.pathname.replace(/^\/demos\/?/, "");
    var slug = path.split("/")[0] || "home";
    if (!ENDPOINT || slug === "opens" || slug === "caller-pack") return;
    if (navigator.webdriver || /bot|crawl|spider|preview|scan|headless/i.test(navigator.userAgent)) return;
    if (/[?&]me=1/.test(location.search)) localStorage.setItem("mf_me", "1");
    if (localStorage.getItem("mf_me") === "1") return;
    var vid = localStorage.getItem("mf_vid");
    if (!vid) { vid = Math.random().toString(36).slice(2, 10); localStorage.setItem("mf_vid", vid); }
    var mobile = /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? "phone" : "computer";
    var body = JSON.stringify({ s: slug, v: vid, d: mobile, r: document.referrer ? new URL(document.referrer).hostname : "" });
    if (!(navigator.sendBeacon && navigator.sendBeacon(ENDPOINT, body))) {
      fetch(ENDPOINT, { method: "POST", mode: "no-cors", body: body, keepalive: true });
    }
  } catch (e) {}
})();
