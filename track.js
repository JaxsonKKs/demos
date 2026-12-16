/* Mainfront demo-open tracker. Logs one row per REAL view to Jaxson's Google Sheet.
   A view only counts once a person has had the page on screen for 5+ seconds AND touched,
   scrolled or clicked it (or kept it on screen 20+ seconds). Link scanners and previews never do that.
   Skips: team devices (any device that opened /opens/, /caller-pack/ or a demo link with ?me=1), bots. */
(function () {
  var ENDPOINT = "https://script.google.com/macros/s/AKfycbzOJwObKAJwxlEugSgV529NqdpAemB-sy6CfIapE_ilLRu_Sr-3ZyQxSPdxPmwU4xtp/exec";
  window.MF_ENDPOINT = ENDPOINT;
  try {
    var path = location.pathname.replace(/^\/demos\/?/, "");
    var slug = path.split("/")[0] || "home";
    if (slug === "opens" || slug === "caller-pack") { localStorage.setItem("mf_me", "1"); return; }
    if (!ENDPOINT) return;
    if (navigator.webdriver || /bot|crawl|spider|preview|scan|headless|lighthouse|facebookexternalhit|whatsapp|slack|discord|telegram|skype|outlook|proofpoint|mimecast|barracuda/i.test(navigator.userAgent)) return;
    if (/[?&]me=1/.test(location.search)) {
      localStorage.setItem("mf_me", "1");
      try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
    }
    if (localStorage.getItem("mf_me") === "1") return;

    var shown = 0, touched = false, sent = false, last = document.hidden ? 0 : Date.now();
    function tick() {
      if (!document.hidden && last) { shown += Date.now() - last; last = Date.now(); }
      if (sent) return;
      if ((touched && shown >= 5000) || shown >= 20000) send();
    }
    function send() {
      sent = true;
      var vid = localStorage.getItem("mf_vid");
      if (!vid) { vid = Math.random().toString(36).slice(2, 10); localStorage.setItem("mf_vid", vid); }
      var mobile = /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? "phone" : "computer";
      var body = JSON.stringify({ s: slug, v: vid, d: mobile, r: document.referrer ? new URL(document.referrer).hostname : "" });
      if (!(navigator.sendBeacon && navigator.sendBeacon(ENDPOINT, body))) {
        fetch(ENDPOINT, { method: "POST", mode: "no-cors", body: body, keepalive: true });
      }
    }
    ["pointerdown", "touchstart", "scroll", "keydown", "wheel"].forEach(function (ev) {
      addEventListener(ev, function () { touched = true; tick(); }, { passive: true, once: true });
    });
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { tick(); last = 0; } else { last = Date.now(); }
    });
    var iv = setInterval(function () { tick(); if (sent) clearInterval(iv); }, 1000);
  } catch (e) {}
})();
