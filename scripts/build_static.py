import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
ASSETS = BASE / "assets"
DIST = BASE / "dist"

REQUIRED = (
    "dashboard.html",
    "content.html",
    "feedback.html",
    "privacy.html",
    "terms.html",
    "config.js",
    "autoupdate.js",
    "vendor/chart.umd.min.js",
)

PLACEHOLDER = "REPLACE_WITH_WEB_CLIENT_ID"
BUILD_TOKEN = "__BUILD_ID__"


def custom_domain():
    domain = os.environ.get("CUSTOM_DOMAIN", "").strip()
    if not domain:
        cname_path = WEB / "CNAME"
        if cname_path.exists():
            domain = cname_path.read_text(encoding="utf-8").strip()
    return domain.replace("https://", "").replace("http://", "").strip("/")


def main():
    missing = [name for name in REQUIRED if not (WEB / name).is_file()]
    if missing:
        raise SystemExit("Missing web files: " + ", ".join(missing))

    config_text = (WEB / "config.js").read_text(encoding="utf-8")
    if PLACEHOLDER in config_text and os.environ.get("ALLOW_PLACEHOLDER") != "1":
        raise SystemExit(
            "web/config.js still contains the placeholder client ID. "
            "Add the Web application OAuth client ID from Google Cloud, "
            "or set ALLOW_PLACEHOLDER=1 to build a preview anyway."
        )

    if DIST.exists():
        if DIST.name != "dist" or DIST.parent != BASE:
            raise SystemExit("Refusing to clean unexpected dist path: " + str(DIST))
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    build_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    def write_page(source, target):
        text = (WEB / source).read_text(encoding="utf-8")
        if BUILD_TOKEN not in text:
            raise SystemExit("Missing " + BUILD_TOKEN + " placeholder in web/" + source)
        (DIST / target).write_text(text.replace(BUILD_TOKEN, build_id), encoding="utf-8")

    write_page("dashboard.html", "index.html")
    write_page("dashboard.html", "dashboard.html")
    write_page("content.html", "content.html")
    write_page("feedback.html", "feedback.html")
    write_page("privacy.html", "privacy.html")
    write_page("terms.html", "terms.html")
    shutil.copy2(WEB / "config.js", DIST / "config.js")
    shutil.copy2(WEB / "autoupdate.js", DIST / "autoupdate.js")

    (DIST / "version.json").write_text(
        json.dumps({"build": build_id}) + "\n", encoding="utf-8"
    )
    (DIST / "assets").mkdir()
    shutil.copy2(ASSETS / "channel-growth-logo.svg", DIST / "assets" / "channel-growth-logo.svg")
    shutil.copy2(ASSETS / "channel-growth-logo-120.png", DIST / "assets" / "channel-growth-logo-120.png")
    shutil.copy2(ASSETS / "favicon.ico", DIST / "favicon.ico")
    shutil.copytree(WEB / "vendor", DIST / "vendor")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    domain = custom_domain()
    if domain:
        (DIST / "CNAME").write_text(domain + "\n", encoding="utf-8")

    files = sorted(
        str(path.relative_to(DIST)).replace("\\", "/")
        for path in DIST.rglob("*")
        if path.is_file()
    )
    extra = ", CNAME " + domain if domain else ""
    print("Built " + str(DIST) + " - " + str(len(files)) + " files" + extra)
    for name in files:
        print("  " + name)


if __name__ == "__main__":
    main()
