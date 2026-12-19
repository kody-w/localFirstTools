"""Exercise the real embedded workspace when Playwright is installed."""
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_project_agent_offline_handoff(tmp_path):
    probe = subprocess.run(
        ['node', '-e', "try{require('playwright')}catch{require('playwright-core')}"],
        cwd=ROOT, capture_output=True,
    )
    if probe.returncode:
        pytest.skip('Optional LocalFirstOS browser driver is not installed')
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
let pw;
try { pw = require('playwright'); } catch { pw = require('playwright-core'); }
(async () => {
  const browser = await pw.chromium.launch();
  try {
    const p = await browser.newPage({viewport:{width:390,height:844}});
    p.setDefaultTimeout(10000);
    const errors = [];
    p.on('pageerror', e => errors.push(e.message));
    await p.route('https://desk.test/**', r => r.fulfill({path:process.cwd()+new URL(r.request().url()).pathname}));
    await p.goto('https://desk.test/localfirstos.html#join');
    await p.locator('#welcome[open]').waitFor();
    const downloadSkill = p.waitForEvent('download');
    await p.route('https://raw.githubusercontent.com/kody-w/localFirstTools/main/landgrab/SKILL.md',
      r=>r.fulfill({path:process.cwd()+'/landgrab/SKILL.md',headers:{'Access-Control-Allow-Origin':'*'}}));
    await p.click('#getSkill');
    assert.equal(fs.readFileSync(await (await downloadSkill).path(),'utf8'),fs.readFileSync('landgrab/SKILL.md','utf8'));
    const handshake = await p.evaluate(()=>rapp.cli('join'));
    assert.equal(handshake.protocol,'rapp.window/1');
    assert.deepEqual(handshake.windows,[]);
    assert.equal(await p.locator('iframe').count(),0);
    assert(await p.isVisible('#welcome'));
    const result = await p.evaluate(async () => {
      const api = await rapp.window.projects();
      return api.run({quantity:100,name:'Fleet',quotes:[
        {name:'Red',unit:900,fee:2000},{name:'Blue',unit:800,fee:11000}
      ]});
    });
    assert.equal(result.rows[0].name,'Blue');
    assert(!await p.isVisible('#welcome'));
    assert.equal(result.tasks.length,2);
    assert.match(result.trace.steps[1].detail,/\$910.00/);
    const frame = p.frameLocator('iframe');
    await p.evaluate(() => {
      const os = rapp.window;
      os.click(os.inspect().controls.find(c=>c.label==='Docs').selector);
    });
    await frame.locator('#notes').fill('private-only');
    await frame.locator('#brief').fill('Review </script> as text');
    await frame.locator('[data-act=review]').click();
    const download = p.waitForEvent('download');
    await p.evaluate(() => rapp.window.project.export('workspace'));
    const file = process.argv[1]+'/Project.html';
    await (await download).saveAs(file);
    assert(!fs.readFileSync(file,'utf8').includes('private-only'));
    await p.context().setOffline(true);
    await p.goto(pathToFileURL(file).href);
    const other = await p.evaluate(async () => {
      const api = rapp.window.project;
      await api.ready;
      return api.run({quantity:50});
    });
    assert.equal(other.rows[0].name,'Red');
    assert.equal(other.stale,true);
    assert.equal(other.brief,'Review </script> as text');
    assert.equal(await p.evaluate(()=>document.body.scrollWidth),390);
    const returned = p.waitForEvent('download');
    await p.evaluate(()=>rapp.window.project.export('branch'));
    const branch = process.argv[1]+'/Alternative.json';
    await (await returned).saveAs(branch);
    await p.context().setOffline(false);
    await p.goto('https://desk.test/localfirst-projects.html');
    await p.waitForSelector('#qty');
    await p.setInputFiles('#restore',branch);
    await p.getByText('Import & compare',{exact:true}).click();
    await p.check('input[value=qty]');
    await p.getByText('Apply selected',{exact:true}).click();
    assert.equal(await p.evaluate(()=>rapp.window.project.inspect().quantity),50);
    assert.deepEqual(errors,[]);
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
""", str(tmp_path)], cwd=ROOT, check=True, timeout=60)
