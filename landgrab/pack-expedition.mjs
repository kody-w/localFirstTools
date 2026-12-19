// Package a reviewed, dependency-free web experiment without executing its code.
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';

const [repo, record, dest] = process.argv.slice(2);
if (!dest) throw Error('Usage: node pack-expedition.mjs REPO RECORD.json NEW_PRIVATE_DIRECTORY');
const git = (...args) => execFileSync('git', ['-C', repo, ...args], {encoding:'utf8', maxBuffer:4_000_000});
const revision = git('rev-parse', 'HEAD').trim();
const report = JSON.parse(readFileSync(record, 'utf8'));
const required = ['name','field','problem','mechanism','falsifier','prior','baseline','result','replay','limits'];
if (report.format !== 'landgrab-expedition-1' || report.stage !== 'candidate' ||
    report.revision !== revision || required.some(k => !report[k]?.trim()) ||
    Object.values(report).some(v => typeof v !== 'string' || v.length > 4000) ||
    JSON.stringify(report).length > 30000) throw Error('Expected a complete candidate pinned to HEAD.');

const read = file => git('show', `${revision}:${file}`);
const hashes = [];
let html = read('index.html')
  .replace(/<link rel="stylesheet" href="([\w.-]+\.css)">/g, (_,file) => {
    const css = read(file);
    if (/<\/style/i.test(css)) throw Error('Cannot inline stylesheet');
    return `<style>${css}</style>`;
  })
  .replace(/<script src="([\w.-]+\.js)"><\/script>/g, (_,file) => {
    const js = read(file).replace(/\r\n?/g,'\n');
    if (/<\/script/i.test(js)) throw Error('Cannot inline script');
    hashes.push(`'sha256-${createHash('sha256').update(js).digest('base64')}'`);
    return `<script>${js}</script>`;
  });
if (/<script\b[^>]*\bsrc\s*=|<link\b[^>]*stylesheet/i.test(html)) throw Error('Unsupported external dependency.');
if (hashes.length) html = html.replace(/(<meta [^>]*Content-Security-Policy[^>]*script-src 'self')(?=;|")/i,
  (_,prefix) => `${prefix} ${hashes.join(' ')}`);
mkdirSync(dest, {mode:0o700});
writeFileSync(join(dest, 'product.html'), html, {mode:0o600, flag:'wx'});
writeFileSync(join(dest, 'expedition.json'), JSON.stringify(report,null,2)+'\n', {mode:0o600, flag:'wx'});
