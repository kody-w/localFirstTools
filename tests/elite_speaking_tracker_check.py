#!/usr/bin/env python3
"""Judge for apps/productivity/elite_speaking_tracker.html. Scores 0-100 on what the page claims.

The page claims to:
  1. keep your notes for clarity, texture and comfort;
  2. log a daily speaking entry (date, topic, notes) and keep the list of past entries;
  3. track the 20-day practice (each topic repeated for 20 days).

Standard library only. Behaviour checks run the page's core script in node (if present) with a fake
storage; one headless Chrome load (if present) checks the page renders with no network.
Usage: python3 tests/elite_speaking_tracker_check.py [page.html] [--json]
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "apps/productivity/elite_speaking_tracker.html"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

NODE_HARNESS = r"""
const src = require('fs').readFileSync(0, 'utf8');
const store = new Map();
const storage = { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)) };
function boot() { const ctx = { localStorage: storage, window: {} }; ctx.window = ctx;
  require('vm').runInNewContext(src, ctx); return ctx.SpeakingTracker; }
const out = {};
try {
  let t = boot();
  t.setNotes('clarity', 'pricing; hiring');
  t.addEntry({ date: '2026-11-01', topic: 'pricing', notes: 'too fast' });
  t.addEntry({ date: '2026-11-02', topic: 'pricing', notes: 'better' });
  t.addEntry({ date: '2026-11-02', topic: 'hiring', notes: 'ok' });
  t.addEntry({ date: '2026-11-02', topic: 'pricing', notes: 'same day again' });
  t = boot();  // reload
  out.notes = t.getNotes('clarity') === 'pricing; hiring';
  out.entries = t.entries().length === 4 && t.entries()[0].date === '2026-11-02';
  const p = t.progress();
  const pricing = p.find(x => x.topic === 'pricing');
  out.progress = !!pricing && pricing.days === 2 && pricing.goal === 20;
  let threw = false; try { t.addEntry({ date: '', topic: 'x', notes: '' }); } catch (e) { threw = true; }
  out.rejects = threw && t.entries().length === 4;
  const backup = t.exportText(); t.importText(backup); out.backup = t.entries().length === 4;
} catch (e) { out.error = String(e); }
console.log(JSON.stringify(out));
"""


def core_script(html):
    m = re.search(r'<script id="core">([\s\S]*?)</script>', html)
    return m.group(1) if m else None


def run_core(html):
    src, node = core_script(html), shutil.which("node")
    if not src or not node:
        return {}
    r = subprocess.run([node, "-e", NODE_HARNESS], input=src, capture_output=True, text=True, timeout=60)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": r.stderr[-300:]}


def headless_dom(path):
    if not os.path.exists(CHROME):
        return None
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}",
                            "--proxy-server=127.0.0.1:9", "--virtual-time-budget=3000", "--dump-dom",
                            path.resolve().as_uri()], capture_output=True, text=True, timeout=120)
    return r.stdout


def judge(path):
    html = path.read_text(encoding="utf-8")
    core = run_core(html)
    dom = headless_dom(path) or ""
    checks = [
        ("works offline: no outside scripts or styles", 15,
         not re.search(r'<(script|link)[^>]+(src|href)=["\']https?:', html)),
        ("notes for clarity, texture and comfort survive a reload", 15, core.get("notes") is True),
        ("daily entries survive a reload, newest first", 20, core.get("entries") is True),
        ("shows days practised per topic toward the 20-day goal", 15, core.get("progress") is True),
        ("refuses an entry with no date", 5, core.get("rejects") is True),
        ("backup can be saved and loaded back", 10, core.get("backup") is True),
        ("entries are shown as plain text", 5,
         "innerHTML" not in (core_script(html) or "") and "innerHTML =" not in html),
        ("has the clarity, texture, comfort and daily log sections", 5,
         all(re.search(r'id="%s"' % s, html) for s in ("clarity", "texture", "comfort", "daily"))),
        # the script must have run and filled both lists (a static page leaves them empty)
        ("one headless load with no network fills the 20-day panel and the entry list", 10,
         "20-day" in dom and re.search(r'<div id="progressList"><', dom) is not None
         and re.search(r'<div id="logs"><', dom) is not None),
    ]
    score = sum(w for _, w, ok in checks if ok)
    return score, [{"check": n, "points": w, "pass": bool(ok)} for n, w, ok in checks], core


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    score, rows, core = judge(Path(args[0]) if args else PAGE)
    if "--json" in sys.argv:
        print(json.dumps({"score": score, "checks": rows, "core": core}, indent=1))
    else:
        for r in rows:
            print(("PASS " if r["pass"] else "FAIL ") + f'{r["points"]:>3}  {r["check"]}')
        print(f"SCORE {score}/100")
