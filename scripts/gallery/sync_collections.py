"""Import the reviewed public sibling checkouts; run from the gallery root."""

from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from urllib.parse import quote

import vibe_gallery_updater as gallery

DEV = Path("../localtoolsdev")
ZOO = Path("../localFirstTools-main")
NEXUS = "origin/claude/nexus-qr-clone-functionality-6bo23m"

# Keep the enhanced local tree only while the reviewed upstream source is unchanged.
LOCAL_UPGRADES = {
    "localFirstTools-main/apps/audio-music/infinite-cave-roguelike-3d.html":
        ("98c2c4bec60d327a912da1653839565e4b6942ef73f4642975e32f63096614e8", " — Daily Descent"),
    "localFirstTools-main/apps/experimental-ai/ray-march-studio.html":
        ("9074668c14d95463eadcda9aead0d3ba2e3627002fcccfcd47030a4267c81e92", " — Cinematic Flights"),
}

# Reviewed dependencies include dynamically constructed paths to sibling apps,
# live feeds, media and shared state, not just literal script/link tags.
HOSTED = set("""
agent-amusement-park agent-worlds-fair looking-glass-inside-one-hash
organism-observatory rappterzoo-cosmos rappterzoo-music-video episode-003-tree
player buzzsaw-dashboard datazoo-hub game-rankings local-first-tools-gallery
molt-priority-dashboard windowed-desktop digg show-hn arcade-cabinet
mission-control museum-gallery zoo-documentary global-time-machine agentzoo-hub
cogito entropy-monitor gene-jackpot ouroboros-molt-visualizer agent-claim
agent-onboarding automation-dashboard federation-hub crowd-heatmap
""".split())

# Most old builds relied on the original tree/API, fail during startup or
# predate permission fixes (e.g. the recorder requested camera access on load).
# Only reviewed standalone editions should be offered as locally runnable.
DEV_LOCAL = {
    "deterministic-universe-explorer", "gravity-echoes", "membrane",
}

# Syntax errors or repeatable startup failures in a fresh browser profile.
SOURCE_ONLY = set("""
agentzoo-economy pressure-cascade dreamwalker synth-studio-daw colony-survival
forgotten-cartographer neuromancer pocket-creature circuit-simulator
""".split())


def git(repo, *args):
    return check_output(["git", "-C", repo, *args])


def files(repo):
    return [Path(p) for p in git(repo, "ls-files", "*.html").decode().splitlines()]


fingerprint = gallery.fingerprint


def sync():
    config_path = Path("vibe_gallery_config.json")
    config = json.loads(config_path.read_text())
    categories = config["vibeGallery"]["categories"]
    canonical = [p for p in files(".") if p.parts[0] != "collections"]
    names = {p.name.casefold() for p in canonical}
    seen = {fingerprint(p.read_bytes()) for p in canonical}
    editions = {}
    refs = {repo: git(repo, "rev-parse", "origin/main").decode().strip()
            for repo in (DEV, ZOO)}

    def include(repo, path, content, mode, label="", category=None):
        digest = fingerprint(content)
        if digest in seen:
            return
        seen.add(digest)
        source = f"{repo.name}/{path}"
        if mode == "local":
            dest = Path("collections") / source
            dest.parent.mkdir(parents=True, exist_ok=True)
            if source in LOCAL_UPGRADES:
                upstream, label = LOCAL_UPGRADES[source]
                if sha256(content).hexdigest() != upstream or not dest.is_file():
                    raise ValueError(f"Review upstream changes or missing upgrade: {dest}")
                content = dest.read_bytes()
            if dest.exists() and dest.read_bytes() != content:
                raise ValueError(f"Review changed edition before overwriting {dest}")
            if not dest.exists():
                dest.write_bytes(content)
            url = str(dest)
        elif mode == "hosted":
            url = f"https://kody-w.github.io/{repo.name}/{quote(str(path))}"
            label += " [Online]"
        else:
            url = f"https://github.com/kody-w/{repo.name}/blob/{refs[repo]}/{quote(str(path))}"
            label += " [Source only]"
        app = gallery.extract_metadata_from_html(dest if mode == "local" else repo / path)
        if not app:
            raise ValueError(f"Missing metadata: {source}")
        if category not in categories:
            category = gallery.categorize_app(path, app)
        editions[source] = dict(app, title=app["title"] + label, path=url,
                                filename=path.name, category=category, featured=False,
                                collectionSource=source)

    for repo, path, label in [
        (DEV, Path("apps/creative/color-palette-generator.html"), " — Offline Studio"),
        (ZOO, Path("apps/creative-tools/unit-converter-suite.html"), " — Workbench"),
    ]:
        include(repo, path, (repo / path).read_bytes(), "local", label, "creative_tools")

    nexus = Path("nexus-share.html")
    if nexus.name not in names:
        include(DEV, nexus, git(DEV, "show", f"{NEXUS}:{nexus}"), "local", " [Online]")

    # Prefer public app paths to identical extension-build and v2 copies.
    for path in sorted(files(DEV), key=lambda p: (len(p.parts), str(p))):
        if path == Path("index.html"):
            continue  # The launcher itself is not an app.
        content = (DEV / path).read_bytes()
        if b'http-equiv="refresh"' in content[:3000].lower():
            continue
        mode = "local" if path.stem in DEV_LOCAL else "source"
        label = " — localtoolsdev edition"
        if path.parts[0] == "chrome-extension-build":
            label += " (extension)"
        include(DEV, path, content, mode, label)

    manifest = json.loads((ZOO / "apps/manifest.json").read_text())
    folders = {c["folder"]: key for key, c in manifest["categories"].items()}
    missing = [p for p in files(ZOO) if len(p.parts) == 3 and p.parts[0] == "apps"
               and p.parts[1] != "archive" and p.name.casefold() not in names]
    counts = Counter(p.name for p in missing)
    for path in missing:
        mode = "hosted" if path.stem in HOSTED else "local"
        if path.stem in SOURCE_ONLY:
            mode = "source"
        label = f" — {path.parent.name}" if counts[path.name] > 1 else ""
        include(ZOO, path, (ZOO / path).read_bytes(), mode, label, folders.get(path.parent.name))

    titles = Counter(a["title"] for a in editions.values())
    for app in editions.values():
        if titles[app["title"]] > 1:
            app["title"] += f" ({Path(app['collectionSource']).stem})"

    gallery.add_collections(categories, list(editions.values()))
    config["vibeGallery"]["lastUpdated"] = date.today().isoformat()
    config_path.write_text(json.dumps(config, indent=2))
    gallery.update_embedded_manifest(Path.cwd())
    print(Counter((a["collectionSource"].split("/")[0], a["path"].split("/")[2]
                   if a["path"].startswith("https://") else "local")
                  for a in editions.values()))


if __name__ == "__main__":
    sync()
