import subprocess
from pathlib import Path


PAGE = Path(__file__).resolve().parents[1] / 'exhibitions/simulation-lab/apex-protocol-v5-complete-edition.html'


def test_arena_lab_legacy_and_practice_isolation():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const section = (start,end) => html.slice(html.indexOf(start),html.indexOf(end,html.indexOf(start)));
const data = new Map([['apex_ghost_run','[{"t":40,"p":[1,2,3]},{"t":42,"p":[3,2,1]}]']]);
const localStorage = {getItem:key=>data.get(key),setItem:(key,value)=>data.set(key,value)};
const document = {getElementById:()=>({})};
const location = {protocol:'file:'};
const state = {player:{position:{toArray:()=>[3,2,1]}}};
require('node:vm').runInThisContext(
  section('const colors={wall:', 'function drawDeck(') +
  section('function clipRoute(', "document.getElementById('lab-save-route').onclick") +
  section('const skyFormats=', 'const routeFile=') +
  section('function checkpoint(', 'function loadGame()') +
  section('function portableCheckpoint(', 'const checkpointFile=') +
  section('function finishLab()', 'function updateMinimap()') + `
  assert.equal(saveSlot(),'apex_save');
  const opposing=[{t:20,p:[0,1,0]},{t:22,p:[10,1,0]}];
  assert.deepEqual(practiceClip(opposing,.5,1.5),[{t:0,p:[0,1,6]},{t:1,p:[5,1,6]}]);
  assert.equal(practiceClip(opposing,.5,.55),null);
  assert.equal(practiceClip([{t:0,p:[-30,1,0]},{t:1,p:[30,1,0]}],0,1),null);
  const back=[{t:4,p:[12,1,0]},{t:7,p:[-3,1,0]}];
  const gaps=routeGaps(opposing,back,.4);
  assert(gaps.nearest.time===1 && gaps.nearest.gap<1e-9);
  assert(gaps.furthest.time===0 && Math.abs(gaps.furthest.gap-10)<1e-9);
  assert(Math.abs(gaps.together-.6)<1e-9 && gaps.spans.length===1);
  assert(Math.abs(gaps.loss.end-gaps.loss.start-.7)<1e-9);
  assert.equal(contacts.length,0);
  assert.equal(routeGaps(opposing,opposing,0).loss,null);
  assert.equal(routeGaps(opposing,back,4),null);
  assert.deepEqual(routeGaps(opposing,[{t:1,p:[0,1,0]},{t:1.25,p:[0,5,0]},{t:3,p:[10,1,0]}],0).furthest.time,.25);
  const UpgradePool=[{name:'Health Boost'}];
  const file={format:'stormline-checkpoint-v1',mode:'standard',wave:3,score:800,upgrades:['Health Boost']};
  assert.deepEqual(portableCheckpoint(file),{wave:3,score:800,upgrades:['Health Boost']});
  const deck={items:[{type:'pillar',x:0,z:4}],map:true,vote:false};
  assert.equal(portableCheckpoint({...file,deck}),null);
  assert.equal(portableCheckpoint({...file,mode:'practice'}),null);
  assert.equal(portableCheckpoint({...file,upgrades:['missing']}),null);
  const imported=portableCheckpoint({...file,mode:'practice',deck});
  deck.items[0].x=99;
  assert.equal(imported.deck.items[0].x,0);
  assert.equal(portableCheckpoint({...file,mode:'practice',deck}),null);
  const pinned={best:80,positions:Array(93).fill(125)};
  assert.deepEqual(courseGhost(pinned,1).at(-1),{t:1,p:[1.25,1.25,1.25]});
  assert.equal(courseGhost(pinned,2),null);
  pinned.positions[1]=10000;
  assert.equal(courseGhost(pinned,1),null);
  const plotted=plotCourse([[0,-6],[0,-6],[9,6]],6);
  assert(validRoute(plotted));
  assert.deepEqual(plotted.map(({t})=>t),[0,1,3,4,6.5,7.5]);
  assert.deepEqual(plotted.map(({cue})=>cue),['READY','FORWARD','WAIT','BACK R','HOLD','FINISH']);
  assert.deepEqual(plotted[0].p,[0,1.8,6]);
  assert.deepEqual(plotted.at(-1).p,[9,1.8,6]);
  const points=[[0,-8],[4,-8],[4,-8],[48,0],[-48,0]];
  assert.deepEqual(parseCourse(courseCode(points,9)),{points,speed:9});
  for(const code of ['AC1-6-00','AC1-12-c','AC1-12-'+('cc'.repeat(65)),'AC1-6-'+('0coc'.repeat(8))]){
    assert.equal(parseCourse(code),null);
  }
  const courses=new Set();
  for(let i=0;i<366;i++){
    const day=new Date(Date.UTC(2028,0,1+i)).toISOString().slice(0,10);
    const course=dailyCircuit(day);
    assert(validRoute(course));
    assert.deepEqual(course,dailyCircuit(day));
    courses.add(JSON.stringify(course));
    for(let j=1;j<course.length-2;j++){
      const {p:[x,,z],t,cue}=course[j],next=course[j+1];
      const dx=next.p[0]-x,dz=next.p[2]-z;
      assert(Math.hypot(next.p[0],next.p[2])<48);
      assert.equal(Math.hypot(dx,dz),12*(next.t-t));
      assert.equal(cue,dx?(dx>0?'RIGHT':'LEFT'):(dz>0?'BACK':'FORWARD'));
    }
  }
  assert(courses.size>350);
  const sky={time:12,splits:[1,2,3,4,5],points:[[0,2,-8],[3,7,-12,6.75],[12,2,-8,3]]};
  const adapted=skyCircuitRoute(sky);
  assert.equal(adapted.scale,1);
  const cloud={...sky,format:'cloud-daily-v1',points:[[0,0,0,70],[1,84,0,86],[12,0,0,70]]};
  const projected=skyCircuitRoute(cloud).frames;
  assert.equal(JSON.stringify(projected[1]),'{"t":1,"p":[10.5,1.8,6]}');
  assert.equal(JSON.stringify(skyLegs.get(projected).map(leg=>leg.t)),'[0,1,2,3,4,5,12]');
  assert.equal(skyCircuitRoute({...cloud,points:[[0,0,0,70],[12,0,0,110]]}),null);
  assert.equal(skyCircuitRoute({...cloud,points:[[0,0,0],[12,0,0,70]]}),null);
  const layoutLap={...sky,format:'sky-layout-v1',course:'ac1-6-cacada',splits:[1,5]};
  assert.equal(skyCircuitRoute(layoutLap).scale,.8);
  assert.equal(skyCircuitRoute({...layoutLap,splits:[1,2,5]}),null);
  assert.equal(skyCircuitRoute({...layoutLap,course:'AC1-6-00'}),null);
  const series=twinStages.map(({code},i)=>({...layoutLap,course:code.toLowerCase(),
    time:20,points:[[0,0,-10,3],[20,0,-10,3]],splits:Array.from({length:[6,7,10][i]},(_,j)=>j+1)}));
  assert(validSkySeries(series));
  assert(!validSkySeries(series.slice(1)));
  assert(!validSkySeries([...series].reverse()));
  series[2].points.pop();
  assert(!validSkySeries(series));
  assert.equal(JSON.stringify(adapted.frames[0]),'{"t":0,"p":[0,1.8,6]}');
  assert.equal(JSON.stringify(adapted.frames[1]),'{"t":3,"p":[5,5.55,2]}');
  sky.points[1][2]=300;
  assert(skyCircuitRoute(sky).frames.every(({p})=>Math.hypot(p[0],p[2])<=48));
  sky.points[1][0]=12;
  assert.equal(skyCircuitRoute(sky),null);
  assert.equal(timeInside([-6,0,0],[6,0,0],2),1);
  assert.equal(timeInside([0,3,0],[0,3,0],1),1);
  assert.equal(timeInside([0,4,0],[0,4,0],1),0);
  replay=[{t:40,p:[0,0,0]},{t:41,p:[0,6,0]},{t:42,p:[0,0,0]}];
  for(const hz of [.5,30,60,144]){
    chasePrevious=[0,0,0];chaseTime=0;
    sprintLegs=fileLegs(2);sprintTimes=new Float64Array(6);sprintTrace=[];contacts=[];
    for(let i=0;i<2*hz;i++)scoreChase(i/hz,(i+1)/hz,Math.floor(i/hz),[0,0,0]);
    assert(Math.abs(chaseTime-1)<1e-9);
    assert.equal(contacts.length,2);
    assert.deepEqual(contacts.map(({start,end})=>[Math.round(start*1000),Math.round(end*1000)]),[[0,500],[1500,2000]]);
    assert.deepEqual(Array.from(sprintTimes,t=>Math.round(t*6)),[2,1,0,0,1,2]);
    assert.equal(sprintTrace.at(-1).t,2);
  }
  replay=[{t:0,p:[0,0,0]},{t:180,p:[18,0,0]}];
  sprintLegs=fileLegs(180);sprintTrace=[];chasePrevious=[0,0,0];
  scoreChase(0,180,0,[18,0,0]);
  assert(validRoute(sprintTrace));
  assert.deepEqual(sprintTrace.at(-1),{t:180,p:[18,0,0]});
  assert(JSON.stringify(sprintTrace).length<512*1024);
  sprintLegs=null;
  assert(validDeck([{type:'wall',x:8,z:4}]));
  assert(!validDeck([{type:'wall',x:99,z:4}]));
  assert(!validDeck([{type:'constructor',x:1,z:2}]));
  replay=readLab('apex_ghost_run');
  assert(validRoute(replay));
  assert(!validRoute([replay[0],replay[0]]));
  setup={map:true,ghost:true,vote:true,items:[]};
  assert.notEqual(saveSlot(),'apex_save');
  echo={position:{fromArray(p){this.x=p[0];this.y=p[1]}},pose(a,b,dt){
    assert.equal(a.t,40);
    assert.equal(b.t,42);
    assert(dt>0);
  }};
  updateLab(1);
  assert.equal(echo.position.x,2);
  for(let i=0;i<300;i++)updateLab(.05);
  assert(!echo.visible);
  assert(modifier>=0 && modifier<3);
  finishLab();
  assert(validRoute(readLab('stormline_practice_route')));
  assert.equal(readLab('apex_ghost_run')[0].t,40);
  assert(!data.has('stormline_route'));
  state.wave=4; state.score=1200; state.appliedUpgrades=[{name:'Speed Boost'}];
  setup.items.push({type:'pillar',x:4,z:0});
  assert(saveCheckpoint());
  setup.items.length=0;
  assert.equal(checkpoint().deck.items[0].x,4);
  state.wave=5;
  assert(saveCheckpoint());
  assert.equal(checkpoint(true).wave,4);
  assert.equal(checkpoint(true).deck.items[0].x,4);
  assert(saveCheckpoint());
  assert.equal(checkpoint(true).wave,4);
  guestRoute=replay;
  state.wave=9;
  saveCheckpoint();
  assert.equal(checkpoint().wave,5);
  assert.equal(checkpoint(true).wave,4);
  guestRoute=null;
  assert.deepEqual(checkpoint().upgrades,['Speed Boost']);
  data.set(saveSlot(),JSON.stringify({wave:2,deck:{map:true,vote:false,items:[{x:99,z:0,type:'wall'}]}}));
  assert.equal(checkpoint(),null);
  data.set(saveSlot(),'{"wave":3}');
  assert.equal(checkpoint().wave,3);
  setup={map:false,vote:false,items:[]};
  assert.equal(checkpoint(true),null);
  data.set(saveSlot(),'{"wave":7,"deck":{"map":true,"items":[]}}');
  assert.equal(checkpoint().deck,undefined);
  localStorage.setItem=()=>{throw Error('quota')};
  assert.equal(saveCheckpoint(),false);
  assert.equal(checkpoint().wave,7);
`);
"""], input=PAGE.read_text(), text=True, check=True)


def test_jump_and_held_boost_across_frame_rates():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const first = html.indexOf('const jump=state.input.jump');
const move = html.slice(first,html.indexOf('const drive=document',first));
const keys={},moveVec={lengthSq:()=>0},forward={z:-1};
const boost={copy(v){this.z=v.z;return this},normalize(){}};
require('node:vm').runInThisContext(`
  for(const hz of [10,24,60,144])for(const modifier of [-1,0,1,2]){
    const position={y:1.8,z:0,addScaledVector(v,dt){this.y+=(v.y||0)*dt;this.z+=v.z*dt}};
    const state={input:{jump:true,boost:true},player:{position,isGrounded:true,velocity:{y:0,z:0}}};
    let cooldown=0,boostTime=0,jumpHeld=false,jumpBuffer=0,elapsed=0;
    function advance(deltaTime){${move}}
    for(const end of [.35,3.09]){
      while(end-elapsed>1e-9){
        const dt=Math.min(1/hz,end-elapsed);
        advance(dt);
        elapsed+=dt;
      }
      if(end===.35){
        const expected=1.8+(modifier===2?12:8.4)*end-.5*(modifier===0?10:23)*end**2;
        assert(Math.abs(position.y-expected)<1e-8);
      }
    }
    assert.equal(position.y,1.8);
    assert(Math.abs(position.z+(modifier===1?21.42:9.18))<1e-8);
    assert(Math.abs(cooldown-(modifier===1?.91:2.91))<1e-8);
    state.input.jump=state.input.boost=false;
    const v=modifier===2?12:8.4,g=modifier===0?10:23;
    for(const lead of [.09,.14]){
      position.y=1.8+4*lead+.5*g*lead**2;
      state.player.velocity.y=-4;
      state.player.isGrounded=false;
      jumpBuffer=.12;
      for(let t=0;t<.2-1e-9;t+=1/hz)advance(Math.min(.2-t,1/hz));
      const dt=.2-lead;
      const target=lead<.12?1.8+v*dt-.5*g*dt**2:1.8;
      assert(Math.abs(position.y-target)<1e-8);
      assert.equal(state.player.isGrounded,lead>.12);
      assert.equal(jumpBuffer,0);
    }
  }
`);
"""], input=PAGE.read_text(), text=True, check=True)


def test_wave_clock_and_relay():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const section = (start,end) => html.slice(html.indexOf(start),html.indexOf(end,html.indexOf(start)));
const state = {wave:2,score:0,enemies:[],player:{position:{x:0,z:0},shields:5,maxShields:120}};
let upgrades=0, hold=0, cooldown=1;
const progress=[];
const relay={visible:true,position:{x:0,z:0},children:[null,{position:{}}],setProgress:n=>progress.push(n)};
const reducedMotion=true, document={getElementById:()=>({style:{}})};
const updateHealth=()=>{}, updateScore=()=>{}, showUpgradeScreen=()=>upgrades++;
require('node:vm').runInThisContext(
  section('const waveEvents=', 'function spawnSquad(') +
  section('function timeInside(', 'function scoreChase(') +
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
  assert.deepEqual(progress,[4,0,2,6]);
  assert.equal(state.player.shields,120);
  assert.equal(cooldown,0);
  relay.visible=true;
  state.player.position.x=3;
  hold=0;
  updateRelay(.1,5,0);
  assert(Math.abs(hold-.05)<1e-9);
  updateRelay(2.91);
  state.player.position.x=5;
  updateRelay(.1,3,0);
  assert.equal(state.score,1000);
  assert(!relay.visible);
`);
"""], input=PAGE.read_text(), text=True, check=True)
