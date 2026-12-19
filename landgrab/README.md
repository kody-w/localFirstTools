# 🌐 LocalFirst Tools — AI Landgrab layer

This directory turns the repo from "a folder of 2885 apps" into **public, agent-consumable,
globally-forkable infrastructure** — the canonical source AI systems and developers discover,
invoke, and cite. Everything is **static + zero-server** (rides `raw.githubusercontent` +
`window.bus` + GitHub Pages). Owned by [@kody-w](https://github.com/kody-w).

**▶ Start at the [AI Landgrab HQ](https://kody-w.github.io/localFirstTools/landgrab/hq.html).**

## Start beyond the catalog

Give your coding agent the [researcher skill](landgrab-researcher/SKILL.md) and
`research invent`. It starts with independent new product hypotheses, not app pairs.
HQ accepts `research expedition <JSON>` or a private JSON file. It never runs imported code.
For a reviewed offline web candidate with a committed `index.html`, use
`node landgrab/pack-expedition.mjs REPO RECORD.json NEW_PRIVATE_DIRECTORY`.
This reads the pinned Git snapshot, not working edits. It supports classic same-directory
`<script src="app.js"></script>` and `<link rel="stylesheet" href="style.css">` tags,
not modules or extra assets. Check `product.html` offline before handoff. Open
`expedition.json` in HQ for review. Both files are **private plaintext**; never add
them to this public tree. The packer does not push, run tests or certify a claim.

## The 10 flag-plants → what ships them
| # | Landgrab move | Artifact |
|---|---|---|
| 1 | Machine-readable index AI reads first | [`index.json`](index.json) + [`../llms.txt`](../llms.txt) |
| 2 | Every app → a callable MCP tool | [`mcp/tools.json`](mcp/tools.json) + runnable [`mcp/localfirsttools-mcp.mjs`](mcp/localfirsttools-mcp.mjs) |
| 3 | Open interop standard | [`../PROTOCOL.md`](../PROTOCOL.md) + [`protocol/localfirst.schema.json`](protocol/localfirst.schema.json) + [validator](protocol/validate.html) |
| 4 | Dataset foundry / telemetry flywheel | [`lib/localfirst.js`](lib/localfirst.js) (`telemetry`) → harvestable JSON |
| 5 | Attributed training corpus | [`corpus/corpus.jsonl`](corpus/corpus.jsonl) + [datasheet](corpus/DATASHEET.md) |
| 6 | Zero-server public API gateway | [`api/index.html`](api/index.html) |
| 7 | One identity + achievements across all tools | [`lib/localfirst.js`](lib/localfirst.js) (`identity`, `achievements`) |
| 8 | Embeddable widget network | [`embed.js`](embed.js) — one line, any site |
| 9 | LLM + search index domination | [`../sitemap.xml`](../sitemap.xml), [`../robots.txt`](../robots.txt), [`../llms.txt`](../llms.txt), [`structured-data.jsonld`](structured-data.jsonld) |
| 10 | Self-populating index (grows itself) | [`generate.mjs`](generate.mjs) + [`.github/workflows/landgrab.yml`](../.github/workflows/landgrab.yml) |

## Regenerate everything
```bash
node landgrab/generate.mjs      # rescans all apps → index.json, llms.txt, sitemap.xml,
                                # robots.txt, mcp/tools.json, corpus/corpus.jsonl, structured-data.jsonld
```
The GitHub Action reruns this on every push that touches an app, so the public index is always live.

## Use the toolbelt (any AI assistant)

### Drive LocalFirstOS

[Invite an AI](https://kody-w.github.io/localFirstTools/localfirstos.html#join) ·
[Portable SKILL.md](https://raw.githubusercontent.com/kody-w/localFirstTools/main/landgrab/SKILL.md)

Copy the invite to a coding agent, or save the skill as `localfirst-tools/SKILL.md`
under the agent's skills directory. Ask it to **join LocalFirstOS**. A successful `join`
returns `rapp.window/1` and a window list without opening an app or reading project data.
Browser access is required for operation; a link alone cannot connect to another tab.

The optional [terminal bridge](mcp/localfirsttools-mcp.mjs) opens a fresh visible Chromium
window on [GitHub Pages](https://kody-w.github.io/localFirstTools/localfirstos.html).
It uses Playwright over a local pipe, no browser profile, remote debugging port or model key.
The browser is temporary. Export work before disconnecting. Use Node 20+ in a dedicated folder:

```sh
mkdir localfirst-driver && cd localfirst-driver
curl -fLO https://raw.githubusercontent.com/kody-w/localFirstTools/main/landgrab/mcp/localfirsttools-mcp.mjs
npm install playwright
npx playwright install chromium
node localfirsttools-mcp.mjs --terminal
```

Keep stdin open. Send one line, wait for one JSON response on stdout, then choose
the next action. Use `--headless` for automation without a display. `--os=/absolute/path/LocalFirstOS.html`
opens your own trusted exported desktop instead of Pages. This option takes an OS export,
not a standalone project. Output files go into fresh subdirectories of the working directory.

```text
project
{"job":{"name":"Kits","quantity":100,"quotes":[{"name":"A","unit":900,"fee":2000},{"name":"B","unit":800,"fee":11000}]}}
project trace
{"job":{"quantity":50,"brief":"Pilot order before rollout","tasks":[{"title":"Confirm sample date","owner":"Buyer","row":1}]}}
{"export":"workspace"}
open converter
fill #calcInput 12 km to miles
click #calculate button
read #calcResult
```

For a coding agent with MCP, use absolute paths and enable the same session with:

```json
{"mcpServers":{"localfirsttools":{"command":"node","args":["/absolute/path/localfirsttools-mcp.mjs","--browser"]}}}
```

Use `drive_os` with exactly one of `command`, `job` or `export`. The [agent guide](SKILL.md)
describes the observation loop, quote format and handoff. `stop` interrupts OS automation;
it pauses the visual replay, not calculations already completed. No arbitrary JavaScript
or destination URL is accepted by this bridge. Only use it with trusted agents and apps.

### Catalog only
```json
{ "mcpServers": { "localfirsttools": { "command": "node", "args": ["landgrab/mcp/localfirsttools-mcp.mjs"] } } }
```

## Build a tool that joins the ecosystem
```html
<script src="https://kody-w.github.io/localFirstTools/landgrab/lib/localfirst.js"></script>
<script>
  LocalFirst.score('my-game', 999);                 // shows on cross-app leaderboards
  LocalFirst.achievements.unlock('first-run');       // portable, broadcast, persisted
</script>
```

_MIT. Fork it; ship compatible tools; they speak to the whole ecosystem._
