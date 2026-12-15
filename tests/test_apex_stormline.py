import subprocess
from pathlib import Path


PAGE = Path(__file__).resolve().parents[1] / 'exhibitions/simulation-lab/apex-protocol-v5-complete-edition.html'


def test_wave_clock_and_relay():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const section = (start,end) => html.slice(html.indexOf(start),html.indexOf(end,html.indexOf(start)));
const state = {wave:2,score:0,enemies:[],player:{position:{x:0,z:0},shields:5,maxShields:120}};
let upgrades=0, hold=0, cooldown=1;
const relay={visible:true,position:{x:0,z:0},children:[null,{position:{}}]};
const reducedMotion=true, document={getElementById:()=>({style:{}})};
const updateHealth=()=>{}, updateScore=()=>{}, showUpgradeScreen=()=>upgrades++;
require('node:vm').runInThisContext(
  section('const waveEvents=', 'function spawnSquad(') +
  section('function updateRelay(', '// ═') + `
  scheduleWaveEvent(()=>scheduleWaveEvent(()=>state.enemies.push({}),500),3000);
  advanceWave(2);
  advanceWave(1);
  advanceWave(.5);
  assert.equal(upgrades,0);
  assert.equal(state.enemies.length,1);
  state.enemies.pop();
  advanceWave(1.5);
  assert.equal(upgrades,1);
  updateRelay(2);
  state.player.position.x=5;
  updateRelay(.1);
  state.player.position.x=0;
  updateRelay(1);
  assert.equal(state.score,0);
  updateRelay(2);
  updateRelay(3);
  assert.equal(state.score,500);
  assert.equal(state.player.shields,120);
  assert.equal(cooldown,0);
`);
"""], input=PAGE.read_text(), text=True, check=True)
