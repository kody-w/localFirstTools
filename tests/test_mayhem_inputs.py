import subprocess
from pathlib import Path


PAGE = Path(__file__).resolve().parents[1] / 'monster-truck-game.html'


def test_race_clock_is_independent_of_refresh_and_pause():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0,'utf8');
const source = html.slice(html.indexOf('// ============= GAME LOOP'),html.indexOf('// ============= EVENT LISTENERS',html.indexOf('// ============= GAME LOOP')));
for (const hz of [30,60,90,120,144]) {
    let ticks = 0;
    const pending = new Set();
    const noop = ()=>{};
    const context = {
        frameRequest:null, lastFrameTime:null, frameDebt:0, raceTime:0, FRAME_DURATION:1000/60,
        gameState:'playing', sprintDate:'2026-12-15', practiceGoal:null, slowMotion:{active:false}, render:noop, processInput:noop,
        rememberTick(){assert.equal(Math.round(context.raceTime/context.FRAME_DURATION),ticks)},
        updateEffects:noop, updateGame:()=>ticks++,
        requestAnimationFrame(fn){const id={fn}; pending.add(id); return id},
        cancelAnimationFrame(id){pending.delete(id)}
    };
    const frame = time=>{
        assert.equal(pending.size,1);
        const [id]=pending;
        pending.delete(id);
        id.fn(time);
    };
    require('node:vm').runInNewContext(source,context);
    context.startClock();
    for(let i=0;i<=10*hz;i++)frame(i*1000/hz);
    assert.equal(ticks,600);
    context.startClock();
    frame(60000);
    assert.equal(ticks,600);
    frame(61000);
    assert.equal(ticks,606);
    context.updateGame=()=>{ticks++;context.gameState='gameover'};
    frame(62000);
    assert.equal(ticks,607);
    assert.equal(pending.size,0);
}
"""], input=PAGE.read_text(), text=True, check=True)


def test_optional_inputs_cancel_late_grants_and_preserve_touch():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const start = html.indexOf('const touchLeft =');
const source = html.slice(start, html.indexOf('// ============= GAME LOOP', start));
const context = {
    document: {getElementById: () => ({
        setAttribute(){}, addEventListener(name, fn){this[name]=fn}, classList:new Set()
    })},
    window: {addEventListener(){}}, performance, pauseGame(){}, playSound(){},
    navigator: {mediaDevices: {}}, audioCtx: {resume(){}},
    triggerHaptic(){}, truck:{targetX:50}, CONFIG:{STEERING_SPEED:5},
    gameState:'playing', isBoosting:false, keys:{}, assert
};
require('node:vm').runInNewContext(source + `
(async () => {
    for (const pedal of pedals) {
        pedal.classList.contains = pedal.classList.has;
        pedal.classList.remove = pedal.classList.delete;
    }
    touchLeft.touchstart({preventDefault(){}});
    touchBoost.touchstart({preventDefault(){}});
    processInput();
    assert.equal(truck.targetX,45);
    touchLeft.touchcancel({targetTouches:[]});
    processInput();
    assert.equal(truck.targetX,45);
    assert(isBoosting);
    let grant, stopped=0;
    navigator.mediaDevices.getUserMedia = () => new Promise(resolve => grant=resolve);
    const pending = toggleInput(voiceButton);
    await Promise.resolve();
    stopInputs();
    grant({getTracks:()=>[{stop:()=>stopped++}]});
    await pending;
    assert.equal(stopped,1);
    assert.equal(micSession,null);
    processInput();
    assert(!isBoosting);
    keys[' ']=true;
    processInput();
    assert(isBoosting);
})()`,context).catch(e=>{console.error(e);process.exitCode=1});
"""], input=PAGE.read_text(), text=True, check=True)
