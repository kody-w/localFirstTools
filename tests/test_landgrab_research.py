"""Browser acceptance checks for the public HQ and private review boundary."""
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_frontier_to_private_review():
    if subprocess.run(
        ['node', '-e', "try{require('playwright')}catch{require('playwright-core')}"],
        cwd=ROOT, capture_output=True,
    ).returncode:
        pytest.skip('Optional browser driver is not installed')
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
let pw;
try { pw=require('playwright'); } catch { pw=require('playwright-core'); }
(async()=>{
 const browser=await pw.chromium.launch();
 try {
  const context=await browser.newContext();
  context.setDefaultTimeout(10000);
  const errors=[];
  context.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  await context.route('**/*',r=>{
   const url=new URL(r.request().url());
   return url.origin==='https://desk.test'?r.fulfill({path:process.cwd()+url.pathname}):r.abort();
  });
  const hq='https://desk.test/landgrab/hq.html';
  const viewer=await context.newPage(),agent=await context.newPage();
  await viewer.setViewportSize({width:390,height:844});
  await viewer.goto(hq);
  assert(await viewer.isVisible('#workshop'));
  await viewer.click('[data-go=frontier]');
  await agent.goto('https://desk.test/localfirstos.html');
  const command=line=>agent.evaluate(line=>rapp.cli('research '+line),line);
  assert.match((await command('invent')).mission,/greenfield/);
  const idea={format:'landgrab-expedition-1',name:'<img src=x onerror=alert(1)>',stage:'candidate',
    field:'Private field',problem:'Unknown',mechanism:'Synthetic',falsifier:'Baseline wins'};
  await assert.rejects(command('expedition '+JSON.stringify(idea)),/Incomplete/);
  idea.stage='hypothesis';
  await command('expedition '+JSON.stringify(idea));
  const saved=await command('invent');
  assert.deepEqual(saved.records,[idea]);
  assert.equal((await command('status')).reviews,0);
  const map=await command('atlas');
  assert(map.some(p=>p.count>0)&&map.some(p=>!p.count));
  await command('start');
  await viewer.locator('#missions').getByText(/Crossover scout/).waitFor();
  await assert.rejects(command('run [[0,[1,2],[3,4]]]'),/quantity/);
  const negative=await command('run [[1000000,[1,2],[3,4]]]');
  assert(!negative.passed);
  await command('verify');
  await assert.rejects(command('submit'),/passing trial/);
  await command('note');
  const both=await command('cycle');
  assert(both.completed);
  assert.equal(both.results.length,2);
  for(const r of both.results){
   assert.notEqual(r.id,r.reproduction);
   assert(r.baseline>r.candidate);
  }
  assert(!await agent.evaluate(async()=> (await indexedDB.databases()).some(d=>d.name==='localfirst-projects-v1')));
  const frame=agent.frameLocator('iframe').first();
  const phrase=require('node:crypto').randomUUID();
  await frame.locator('#pass').fill(phrase);
  const event=agent.waitForEvent('download');
  await frame.locator('#seal').click();
  const buffer=fs.readFileSync(await (await event).path());
  assert(!buffer.includes('Crossover scout')&&!buffer.includes(phrase)&&!buffer.includes(idea.field));
  await viewer.click('[data-go=vault]');
  const file={name:'review.json',mimeType:'application/json',buffer};
  await viewer.fill('#pass',phrase+'x');
  await viewer.setInputFiles('#vaultFile',file);
  await viewer.locator('#notice').getByText(/Cannot open/).waitFor();
  assert.equal(await viewer.locator('#reviews .panel').count(),0);
  await viewer.fill('#pass',phrase);
  await viewer.setInputFiles('#vaultFile',file);
  await viewer.locator('#reviews .panel').first().waitFor();
  assert.equal(await viewer.locator('#reviews .panel').count(),2);
  assert.equal(await viewer.locator('#notes .panel').count(),1);
  await viewer.click('[data-recheck="0"]');
  assert(await viewer.isDisabled('#submit'));
  const trial=await viewer.evaluate(()=>landgrab.command('verify'));
  assert(trial.same&&trial.passed);
  assert.deepEqual((await viewer.evaluate(()=>landgrab.command('invent'))).records,[idea]);
  assert.equal(await viewer.locator('#voyages img').count(),0);
  for(const name of ['invent','atlas','frontier','laboratory','evidence','vault','registry','armory']){
   await viewer.click(`[data-go="${name}"]`);
   assert(await viewer.isVisible(`[data-v="${name}"]`));
   assert(await viewer.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name);
  }
  const entries=await viewer.evaluate(()=>landgrab.command('registry onboarding'));
  assert.equal(entries.length,1);
  assert(!JSON.stringify(entries).includes(both.results[0].id));
  assert.deepEqual(errors,[]);
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
"""], cwd=ROOT, check=True, timeout=90)
