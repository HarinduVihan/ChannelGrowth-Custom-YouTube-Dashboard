/* Shows a small refresh prompt when a newer build is deployed than the page in this tab. */
(function () {
  "use strict";

  var CHECK_INTERVAL = 5 * 60 * 1000;
  var banner = null;
  var lastCheck = 0;

  function refresh() {
    try {
      var url = new URL(location.href);
      url.searchParams.set("v", String(Date.now()));
      location.replace(url.toString());
    } catch (e) {
      location.reload();
    }
  }

  function dismiss() {
    if (banner && banner.parentNode) banner.parentNode.removeChild(banner);
    banner = null;
  }

  function show() {
    if (banner) return;
    banner = document.createElement("div");
    banner.setAttribute("role", "status");
    banner.style.cssText =
      "position:fixed;left:50%;bottom:18px;transform:translateX(-50%);" +
      "z-index:2147483647;display:flex;align-items:center;gap:12px;" +
      "max-width:calc(100vw - 28px);padding:10px 12px 10px 14px;" +
      "border:1px solid #ff0033;border-radius:10px;background:#1b1013;" +
      "color:#f3e6e8;font:13px/1.4 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;" +
      "box-shadow:0 10px 30px rgba(0,0,0,0.45)";

    var text = document.createElement("span");
    text.textContent = "A newer version of ChannelGrowth is available.";
    text.style.cssText = "flex:1 1 auto;min-width:0";

    var update = document.createElement("button");
    update.type = "button";
    update.textContent = "Refresh";
    update.style.cssText =
      "flex:0 0 auto;padding:6px 12px;border:1px solid #ff0033;border-radius:999px;" +
      "background:rgba(255,0,51,0.16);color:#ffd6dd;font:inherit;font-weight:650;cursor:pointer";
    update.addEventListener("click", refresh);

    var close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Dismiss");
    close.textContent = "\u00d7";
    close.style.cssText =
      "flex:0 0 auto;width:26px;height:26px;padding:0;border:0;border-radius:50%;" +
      "background:transparent;color:#b9a6ab;font:18px/1 system-ui,sans-serif;cursor:pointer";
    close.addEventListener("click", dismiss);

    banner.appendChild(text);
    banner.appendChild(update);
    banner.appendChild(close);
    document.body.appendChild(banner);
  }

  function currentBuild() {
    var meta = document.querySelector('meta[name="channelgrowth-build"]');
    return meta && meta.content ? meta.content : "";
  }

  function check() {
    lastCheck = Date.now();
    var current = currentBuild();
    if (!window.fetch || !current || current === "__BUILD_ID__") return;

    fetch("version.json", { cache: "no-store" })
      .then(function (response) {
        return response.ok ? response.json() : null;
      })
      .then(function (data) {
        if (data && data.build && data.build !== current) show();
      })
      .catch(function () {
        /* offline or missing version file: stay quiet */
      });
  }

  function maybeCheck() {
    if (Date.now() - lastCheck >= CHECK_INTERVAL) check();
  }

  check();
  document.addEventListener("visibilitychange", maybeCheck);
  window.addEventListener("focus", maybeCheck);
})();
