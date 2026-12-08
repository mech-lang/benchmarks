import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import {compactViewHash,expandViewHash} from '../src/compact_links.mjs';
import {compressLink,decompressLink,MAX_LENGTH} from '../src/link_compression.mjs';

const parameters=hash=>Object.fromEntries([...new URLSearchParams(hash.slice(1))]
  .map(([key,value])=>[key,key==='tab'?parameters('#'+value):value]));
const cases=JSON.parse(readFileSync(new URL('../publications/luau-v1/live-view-links.json',import.meta.url))).cases;
const lengths=[];
for(const row of cases){
  const url=new URL(row.url),compact=compactViewHash(url.hash);
  assert.deepEqual(parameters(expandViewHash(compact)),parameters(url.hash),row.name+' preserves every parameter, including saved tab');
  assert.ok(compact.length<=url.hash.length);
  lengths.push({name:row.name,old:row.url.length,compact:row.url.length-url.hash.length+compact.length});
}
assert.equal(compactViewHash('#v=1'),'#v=1','Keep an already-short default link');
const language='#v=1&view=language&language=luau';
assert.equal(compactViewHash(language),'#s=2~5=4&m=luau','Stable v2 wire format');
assert.deepEqual(parameters(expandViewHash('#s=2~5=4&m=luau')),parameters(language));
for(const query of ['λ 🐝 __proto__ <script> a+b & c\n日本語','__proto__'.repeat(80),'x'.repeat(500)]){
  const hash='#'+new URLSearchParams({v:'1',query,view:'data'});
  assert.deepEqual(parameters(expandViewHash(compactViewHash(hash))),parameters(hash));
}
const explicitEmpty='#v=1&benchmarks=&languages=&ellipses=&disabled=&rows=%5B%5D';
assert.deepEqual(parameters(expandViewHash(compactViewHash(explicitEmpty))),parameters(explicitEmpty));
for(const hash of ['#s=9.abc','#s=2.','#s=2.!!!','#s=2.AA','#s=2~__proto__=x','#s=2~5=99',
  '#s=2~19=%7B%2219%22%3A%7B%7D%7D','#s=2.'+compressLink('{"__proto__":{}}'),
  '#s=2.'+compressLink('['+'a'.repeat(MAX_LENGTH)+']'), '#s=2.'+'a'.repeat(MAX_LENGTH)])
  assert.equal(expandViewHash(hash),null,'Reject malformed, unsupported, nested or oversized data');
assert.equal(decompressLink(compressLink('a'.repeat(MAX_LENGTH+1))),null,'Bound expanded output, not just URL size');
assert.equal(expandViewHash(null),null);
const sample=new URL(cases.find(row=>row.url.length>900).url).hash;
const started=performance.now();
for(let i=0;i<1000;i++)assert.ok(compactViewHash(sample).startsWith('#s=2.'));
console.log(JSON.stringify({status:'PASSED',archived_views:cases.length,lengths,encode_mean_ms:(performance.now()-started)/1000}));
