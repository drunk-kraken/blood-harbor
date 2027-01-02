(function () {
  "use strict";
  var endpoint = "https://abacus.jasoncameron.dev/hit/drunk-kraken.github.io/";
  var aliases = {
    x: "x", "x-growth": "x-growth", devto: "devto", hashnode: "hashnode",
    harbor: "harbor", bloodharbor: "harbor", bloodbyexample: "harbor", brimstone: "harbor",
    discord: "discord", "blood-discord": "discord",
    newsletters: "newsletters", newsletter: "newsletters", "state-of-blood": "newsletters", stateofblood: "newsletters",
    reddit: "reddit", quora: "quora", github: "github",
    other: "other", referral: "referral",
    devshot: "devshot", aitoolsnewsletter: "aitoolsnewsletter", wdrl: "wdrl"
  };
  var storageKey = "drunk-kraken-acquisition";
  var params = new URLSearchParams(location.search);
  var incoming = params.get("utm_source");
  var acquisition = null;
  function validContent(v) { return typeof v === "string" && /^[a-z0-9-]{1,24}$/.test(v); }
  try { acquisition = JSON.parse(sessionStorage.getItem(storageKey) || "null"); } catch (e) { acquisition = null; }
  if (!acquisition ||
      !Object.prototype.hasOwnProperty.call(aliases, acquisition.channel)) acquisition = null;
  if (incoming !== null) {
    // Unknown utm_source goes to "other" instead of being lost in "direct".
    acquisition = {
      channel: Object.prototype.hasOwnProperty.call(aliases, incoming) ? aliases[incoming] : "other",
      content: validContent(params.get("utm_content")) ? params.get("utm_content") : ""
    };
    try {
      if (acquisition) sessionStorage.setItem(storageKey, JSON.stringify(acquisition));
      else sessionStorage.removeItem(storageKey);
    } catch (e) {}
  }
  // No UTM but arriving from another site: count as "referral", not "direct".
  if (!acquisition && incoming === null) {
    var refHost = "";
    try { refHost = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) { refHost = ""; }
    if (refHost && refHost !== location.hostname) {
      acquisition = {channel: "referral", content: ""};
      try { sessionStorage.setItem(storageKey, JSON.stringify(acquisition)); } catch (e) {}
    }
  }
  var channel = acquisition ? acquisition.channel : "direct";

  function expirePromo() {
    if (Date.now() < Date.parse("2027-01-12T02:59:00Z")) return;
    document.querySelectorAll("[data-bloodlaunch]").forEach(function (el) { el.hidden = true; el.style.display = "none"; });
  }
  expirePromo();
  document.addEventListener("DOMContentLoaded", expirePromo);

  function hit(event, counterChannel) {
    if (location.hostname !== "drunk-kraken.github.io") return;
    var day = new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString().slice(0, 10);
    fetch(endpoint + event + "-" + (counterChannel || channel) + "-" + day, {
      method: "GET", keepalive: true, credentials: "omit", referrerPolicy: "no-referrer"
    }).catch(function () {});
  }
  hit("visits");
  // Per-piece counters (visits-c-<utm_content>-<date>), only for a valid utm_content.
  var contentKey = acquisition && acquisition.content ? "c-" + acquisition.content : "";
  if (contentKey) hit("visits", contentKey);

  function storeLink(event) {
    var a = event.target && event.target.closest ? event.target.closest("a[href]") : null;
    if (!a) return null;
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return null; }
    if (u.hostname === "whop.com" || u.hostname === "www.whop.com" || u.hostname === "blueprintkits.gumroad.com") return {a:a,u:u};
    return null;
  }
  var checkoutPaths = ["/checkout/ch_XleeOd85YDv2pqj", "/checkout/ch_cCNRZIqVfWvL7V0", "/checkout/ch_0TH7stslrc6wRuu", "/checkout/ch_rWDsFRbvG47HJlD", "/checkout/ch_Y495Kpuys7GqsfE", "/checkout/ch_YGKwYMz0jKMTUw6", "/checkout/ch_C5VbnHhbBAYyRWI"];
  var checkoutByChannel = {
    "x": "https://whop.com/checkout/ch_XleeOd85YDv2pqj/",
    "devto": "https://whop.com/checkout/ch_cCNRZIqVfWvL7V0/",
    "hashnode": "https://whop.com/checkout/ch_0TH7stslrc6wRuu/",
    "harbor": "https://whop.com/checkout/ch_rWDsFRbvG47HJlD/",
    "newsletters": "https://whop.com/checkout/ch_Y495Kpuys7GqsfE/",
    "discord": "https://whop.com/checkout/ch_YGKwYMz0jKMTUw6/",
    "reddit": "https://whop.com/checkout/ch_C5VbnHhbBAYyRWI/"
};
  function attribute(event) {
    var link = storeLink(event);
    if (!link || !acquisition) return link;
    var nlSources = {devshot: 1, aitoolsnewsletter: 1, wdrl: 1};
    var groupChannel = nlSources[acquisition.channel] ? "newsletters" : acquisition.channel;
    // Beginner product: keep attribution on its own checkouts.
    var curiousPath = link.u.pathname.replace(/\/$/, "");
    var curiousPaths = ["/checkout/ch_5Yhft6DFyFtiAzN", "/checkout/ch_0727aTloF7mQtHM", "/checkout/ch_NGxrqk2ABbtTqYa", "/checkout/ch_Dh0KlxyMve5whlX", "/checkout/ch_fbLTR1KHHDjhNgw", "/checkout/ch_GxzBSNujTOmFQAU", "/checkout/ch_UmrtRKKyNxUUw8p"];
    var curiousByChannel = {"x": "https://whop.com/checkout/ch_5Yhft6DFyFtiAzN/", "devto": "https://whop.com/checkout/ch_0727aTloF7mQtHM/", "hashnode": "https://whop.com/checkout/ch_NGxrqk2ABbtTqYa/", "harbor": "https://whop.com/checkout/ch_Dh0KlxyMve5whlX/", "newsletters": "https://whop.com/checkout/ch_fbLTR1KHHDjhNgw/", "discord": "https://whop.com/checkout/ch_GxzBSNujTOmFQAU/", "reddit": "https://whop.com/checkout/ch_UmrtRKKyNxUUw8p/"};
    if ((link.u.hostname === "whop.com" || link.u.hostname === "www.whop.com") &&
        (curiousPaths.indexOf(curiousPath) !== -1 ||
         curiousPath === "/checkout/plan_qkks8tOzr3D2a" ||
         curiousPath === "/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken")) {
      var curiousChannel = groupChannel === "x-growth" ? "x" : groupChannel;
      if (Object.prototype.hasOwnProperty.call(curiousByChannel, curiousChannel)) {
        link.u = new URL(curiousByChannel[curiousChannel]);
        link.a.href = curiousByChannel[curiousChannel];
        return link;
      }
    }
    var checkouts = checkoutPaths;
    if ((link.u.hostname === "whop.com" || link.u.hostname === "www.whop.com") &&
        (checkouts.indexOf(link.u.pathname.replace(/\/$/, "")) !== -1 ||
         /^\/checkout\/plan_gHnxlBqbMUIr8\/?$/.test(link.u.pathname))) {
      var target = Object.prototype.hasOwnProperty.call(checkoutByChannel, groupChannel)
        ? checkoutByChannel[groupChannel] : null;
      if (target) {
        link.u = new URL(target);
        link.a.href = target;
        return link;
      }
    }
    // AI Prompts product: keep attribution on its own checkouts.
    var promptsPath = link.u.pathname.replace(/\/$/, "");
    var promptsPaths = ["/checkout/ch_abYkgiufeDGjIU5", "/checkout/ch_NyGizGq4GOzqfXY", "/checkout/ch_ZXOFzQknfLmQIkx", "/checkout/ch_SEeBNZnP10tFpQh", "/checkout/ch_WdbQSWmvmhr2AYq", "/checkout/ch_gcQ6U2LhZkAMDSd", "/checkout/ch_q3IcFkC4mvSovGt"];
    var promptsByChannel = {"x": "https://whop.com/checkout/ch_abYkgiufeDGjIU5/", "devto": "https://whop.com/checkout/ch_NyGizGq4GOzqfXY/", "hashnode": "https://whop.com/checkout/ch_ZXOFzQknfLmQIkx/", "harbor": "https://whop.com/checkout/ch_SEeBNZnP10tFpQh/", "newsletters": "https://whop.com/checkout/ch_WdbQSWmvmhr2AYq/", "discord": "https://whop.com/checkout/ch_gcQ6U2LhZkAMDSd/", "reddit": "https://whop.com/checkout/ch_q3IcFkC4mvSovGt/"};
    if ((link.u.hostname === "whop.com" || link.u.hostname === "www.whop.com") &&
        (promptsPaths.indexOf(promptsPath) !== -1 ||
         promptsPath === "/checkout/plan_pWVXW5CES3M8G" ||
         promptsPath === "/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken")) {
      var promptsChannel = groupChannel === "x-growth" ? "x" : groupChannel;
      if (Object.prototype.hasOwnProperty.call(promptsByChannel, promptsChannel)) {
        link.u = new URL(promptsByChannel[promptsChannel]);
        link.a.href = promptsByChannel[promptsChannel];
        return link;
      }
    }
    if ((link.u.hostname === "whop.com" || link.u.hostname === "www.whop.com") &&
        link.u.pathname.replace(/\/$/, "") === "/blueprint-kits/blood-always-current-unofficial-by-the-drunk-kraken") return link;
    link.u.searchParams.set("utm_source", acquisition.channel);
    link.u.searchParams.set("utm_campaign", "blood-ene");
    var medium = {x:"social","x-growth":"social",devto:"article",hashnode:"article",harbor:"article",discord:"community",newsletters:"newsletter",reddit:"community",quora:"community",github:"repo",other:"other",referral:"referral",devshot:"newsletter",aitoolsnewsletter:"newsletter",wdrl:"newsletter"};
    link.u.searchParams.set("utm_medium", medium[acquisition.channel] || "article");
    if (acquisition.content) link.u.searchParams.set("utm_content", acquisition.content);
    else link.u.searchParams.delete("utm_content");
    link.a.href = link.u.toString();
    return link;
  }
  // Update before opening a link normally, in a new tab, or from the context menu.
  ["pointerdown", "contextmenu", "focusin"].forEach(function (name) {
    document.addEventListener(name, attribute, true);
  });
  document.addEventListener("click", function (event) {
    if (attribute(event)) { hit("clicks"); if (contentKey) hit("clicks", contentKey); }
  }, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1 && attribute(event)) { hit("clicks"); if (contentKey) hit("clicks", contentKey); }
  }, true);
  // Separate counter for subscription clicks (clicks-sub-always-current-<date>).
  // General store click counting above also counts these Whop links.
  function subscriptionClick(event) {
    try {
      var link = storeLink(event);
      if (!link) return;
      if ((link.u.hostname === "whop.com" || link.u.hostname === "www.whop.com") &&
          link.u.pathname.replace(/\/$/, "") === "/blueprint-kits/blood-always-current-unofficial-by-the-drunk-kraken") {
        hit("clicks", "sub-always-current");
      }
    } catch (e) {}
  }
  document.addEventListener("click", subscriptionClick, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1) subscriptionClick(event);
  }, true);

  // Count free ZIP downloads separately, regardless of acquisition channel.
  function freeDownload(event) {
    try {
      if (location.pathname !== "/blood-harbor/free/" && location.pathname !== "/blood-harbor/free/index.html" && location.pathname !== "/blood-harbor/free") return;
      var a = event.target && event.target.closest ? event.target.closest("a[href][download]") : null;
      if (!a) return;
      var u = new URL(a.href, location.href);
      if (u.origin === location.origin && (/^\/blood-harbor\/downloads\/blood-agents-lite-v0\.0\.\d+\.zip$/.test(u.pathname))) hit("clicks", "free");
    } catch (e) {}
  }
  document.addEventListener("click", freeDownload, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1) freeDownload(event);
  }, true);
  // Count clicks on Gumroad links separately (clicks-gumroad-<date>), without blocking navigation.
  function gumroadClick(event) {
    try {
      var a = event.target && event.target.closest ? event.target.closest("a[href]") : null;
      if (!a) return;
      var u = new URL(a.href, location.href);
      if (u.hostname === "blueprintkits.gumroad.com") hit("clicks", "gumroad");
    } catch (e) {}
  }
  document.addEventListener("click", gumroadClick, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1) gumroadClick(event);
  }, true);
  // Beginner section counters, separate from acquisition-channel counters.
  var beginnerPages = {
    "/blood-harbor/start": "start",
    "/blood-harbor/guides/your-first-blood-script": "guide-first-script",
    "/blood-harbor/guides/automate-a-boring-task-with-blood": "guide-organize",
    "/blood-harbor/guides/batch-rename-photos": "guide-rename-photos",
    "/blood-harbor/guides/count-words-in-a-text-file": "guide-word-count",
    "/blood-harbor/guides/random-dinner-generator": "guide-dinner-picker",
    "/blood-harbor/guides/sum-by-category-csv": "guide-sum-by-category",
    "/blood-harbor/guides/simple-shopping-list-terminal": "guide-shopping-list",
    "/blood-harbor/guides/split-a-text-file": "guide-split-text-file",
    "/blood-harbor/guides/remove-duplicate-lines": "guide-remove-duplicate-lines",
    "/blood-harbor/guides/turn-a-list-into-a-checklist": "guide-turn-a-list-into-a-checklist"
  };
  try {
    var beginnerPage = location.pathname.replace(/index\.html$/, "").replace(/\/$/, "");
    if (Object.prototype.hasOwnProperty.call(beginnerPages, beginnerPage)) hit("visits", beginnerPages[beginnerPage]);
  } catch (e) {}
  function beginnerClick(event) {
    try {
      var a = event.target && event.target.closest ? event.target.closest("a[href]") : null;
      if (!a) return;
      var u = new URL(a.href, location.href);
      if (u.origin === location.origin && /^\/blood-harbor\/downloads\/blood-beginner-templates-v0\.0\.\d+\.zip$/.test(u.pathname)) {
        hit("clicks", "beginner-templates");
        return;
      }
      if (u.hostname === "whop.com" || u.hostname === "www.whop.com") {
        var path = u.pathname.replace(/\/$/, "");
        var curious = ["/checkout/ch_5Yhft6DFyFtiAzN", "/checkout/ch_0727aTloF7mQtHM", "/checkout/ch_NGxrqk2ABbtTqYa", "/checkout/ch_Dh0KlxyMve5whlX", "/checkout/ch_fbLTR1KHHDjhNgw", "/checkout/ch_GxzBSNujTOmFQAU", "/checkout/ch_UmrtRKKyNxUUw8p"];
        if (curious.indexOf(path) !== -1 || path === "/checkout/plan_qkks8tOzr3D2a" ||
            path === "/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken") hit("clicks", "curious");
        var prompts = ["/checkout/ch_abYkgiufeDGjIU5", "/checkout/ch_NyGizGq4GOzqfXY", "/checkout/ch_ZXOFzQknfLmQIkx", "/checkout/ch_SEeBNZnP10tFpQh", "/checkout/ch_WdbQSWmvmhr2AYq", "/checkout/ch_gcQ6U2LhZkAMDSd", "/checkout/ch_q3IcFkC4mvSovGt"];
        if (prompts.indexOf(path) !== -1 || path === "/checkout/plan_pWVXW5CES3M8G" ||
            path === "/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken") hit("clicks", "prompts");
      }
    } catch (e) {}
  }
  // Count clicks from Harbor to the free GitHub templates, separately from store clicks.
  function githubTemplatesClick(event) {
    try {
      var a = event.target && event.target.closest ? event.target.closest("a[data-github-templates]") : null;
      if (a) hit("clicks", "github-templates");
    } catch (e) {}
  }
  document.addEventListener("click", githubTemplatesClick, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1) githubTemplatesClick(event);
  }, true);

  document.addEventListener("click", beginnerClick, true);
  document.addEventListener("auxclick", function (event) {
    if (event.button === 1) beginnerClick(event);
  }, true);
})();
