/* Mainfront demo-open tracker. Logs one row per REAL view to Jaxson's Google Sheet.
   A view only counts once a person has had the page on screen for 5+ seconds AND touched,
   scrolled or clicked it (or kept it on screen 20+ seconds). Link scanners and previews never do that.
   Skips: team devices (any device that opened /opens/, /caller-pack/, mainfront.ca/me or a demo link with ?me=1), bots.
   Real sites (mainfront.ca's own pages and client sites) are logged apart from demos:
     site--<site>--<page>  one row per page view, same "real view" rule but 3+ seconds
     tap--<site>--<kind>   call, text, email, directions or form, once per kind per page load
   Each domain keeps its own team mark: mainfront.ca/me and tirebiterz.ca/me. */
(function () {
  var ENDPOINT = "https://script.google.com/macros/s/AKfycbzOJwObKAJwxlEugSgV529NqdpAemB-sy6CfIapE_ilLRu_Sr-3ZyQxSPdxPmwU4xtp/exec";
  window.MF_ENDPOINT = ENDPOINT;
  try {
    /* Works for both homes: jaxsonkks.github.io/demos/<slug>/ and the short links mainfront.ca/<slug> */
    var parts = location.pathname.toLowerCase().replace(/^\/demos(?=\/|$)/, "").split("/").filter(Boolean);
    if (parts[0] === "mainfront" && parts[1]) parts.shift();
    var slug = parts[0] || "home";
    var host = location.hostname.replace(/^www\./, ""), site = "", page = "home";
    if (/\.(workers|pages)\.dev$/.test(host) || slug === "clients") return;
    if (host === "tirebiterz.ca") { site = "tirebiterz"; page = parts.join("-") || "home"; }
    else if (["about", "contact", "pricing", "website-design", "website-development", "work"].indexOf(slug) >= 0) {
      if (host !== "mainfront.ca") return;
      site = "mainfront"; page = slug;
    }
    /* mainfront.ca/?shop=Joes+Tire puts a shop's name on the home page sign. Logged as shop--joes-tire.
       Plain visits to the mainfront.ca home page are logged as site--mainfront--home. */
    if (slug === "home" && host === "mainfront.ca") {
      site = "mainfront";
      var shop = (new URLSearchParams(location.search).get("shop") || "").normalize("NFD").replace(/[\u0300-\u036f'\u2019]/g, "")
        .toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 50);
      slug = shop ? "shop--" + shop : "";
    }
    if (site && slug.indexOf("shop--") !== 0) slug = ("site--" + site + "--" + page.replace(/[^a-z0-9-]+/g, "-")).slice(0, 60);
    /* 404 pages set MF_BROKEN; the dead address is logged as broken--part--part */
    var broken = !!window.MF_BROKEN;
    if (broken) slug = ("broken--" + parts.join("--").replace(/[^a-z0-9-]+/g, "-")).slice(0, 60);
    if (slug === "opens" || slug === "caller-pack" || slug === "me") { localStorage.setItem("mf_me", "1"); return; }
    if (!ENDPOINT) return;
    if (navigator.webdriver || /bot|crawl|spider|preview|scan|headless|lighthouse|facebookexternalhit|whatsapp|slack|discord|telegram|skype|outlook|proofpoint|mimecast|barracuda/i.test(navigator.userAgent)) return;
    if (/[?&]me=1/.test(location.search)) {
      localStorage.setItem("mf_me", "1");
      try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
    }
    if (localStorage.getItem("mf_me") === "1" || !slug) return;

    var shown = 0, touched = false, sent = false, last = document.hidden ? 0 : Date.now();
    function tick() {
      if (!document.hidden && last) { shown += Date.now() - last; last = Date.now(); }
      if (sent) return;
      if ((broken && shown >= 1000) || (touched && shown >= (site ? 3000 : 5000)) || shown >= 20000) send();
    }
    function send() { sent = true; post(slug); }
    function post(what) {
      var vid = localStorage.getItem("mf_vid");
      if (!vid) { vid = Math.random().toString(36).slice(2, 10); localStorage.setItem("mf_vid", vid); }
      var mobile = /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? "phone" : "computer";
      var body = JSON.stringify({ s: what, v: vid, d: mobile, r: document.referrer ? new URL(document.referrer).hostname : "" });
      if (!(navigator.sendBeacon && navigator.sendBeacon(ENDPOINT, body))) {
        fetch(ENDPOINT, { method: "POST", mode: "no-cors", body: body, keepalive: true });
      }
    }
    ["pointerdown", "touchstart", "scroll", "keydown", "wheel"].forEach(function (ev) {
      addEventListener(ev, function () { touched = true; tick(); }, { passive: true, once: true });
    });
    if (site) {
      var done = {};
      var tap = function (kind) {
        if (done[kind]) return;
        done[kind] = 1;
        if (!sent) send();
        post("tap--" + site + "--" + kind);
      };
      document.addEventListener("click", function (ev) {
        var a = ev.isTrusted && ev.target.closest && ev.target.closest("a[href]");
        if (!a) return;
        var h = a.getAttribute("href");
        if (/^tel:/i.test(h)) tap("call");
        else if (/^sms:/i.test(h)) tap("text");
        else if (/^mailto:/i.test(h)) tap("email");
        else if (/google\.[a-z.]+\/maps\/dir/i.test(h)) tap("directions");
      }, true);
      document.addEventListener("submit", function (ev) {
        if (ev.isTrusted && [].some.call(ev.target.elements, function (x) { return /^(INPUT|TEXTAREA)$/.test(x.tagName) && x.value && x.value.trim(); })) tap("form");
      }, true);
    }
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { tick(); last = 0; } else { last = Date.now(); }
    });
    var iv = setInterval(function () { tick(); if (sent) clearInterval(iv); }, 1000);
  } catch (e) {}
})();
