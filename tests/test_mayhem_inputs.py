import subprocess
from pathlib import Path


PAGE = Path(__file__).resolve().parents[1] / 'monster-truck-game.html'


def test_optional_inputs_cancel_late_grants_and_preserve_touch():
    subprocess.run(['node', '-e', r"""
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0, 'utf8');
const start = html.indexOf('const handButton =');
const source = html.slice(start, html.indexOf('// ============= GAME LOOP', start));
const context = {
    document: {getElementById: () => ({setAttribute(){}})},
    window: {addEventListener(){}}, performance, pauseGame(){}, playSound(){},
    navigator: {mediaDevices: {}}, audioCtx: {resume(){}},
    touchBoost: {classList: {held:true, contains(){return this.held}, remove(){this.held=false}}},
    gameState:'playing', isBoosting:false, keys:{}, assert
};
require('node:vm').runInNewContext(source + `
(async () => {
    processInput();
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
