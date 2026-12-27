import {run,defaults,recipe} from './pipeline.mjs';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const hash=s=>createHash('sha256').update(s).digest('hex');
const custom=process.argv[2] && JSON.parse(fs.readFileSync(process.argv[2],'utf-8'));
const dir=process.argv[3] || (custom?'render':'samples');
fs.mkdirSync(dir,{recursive:true});
const cases=custom?{custom:recipe(custom)}:{
  master:defaults,loose:{linked:false},raw:{tolerance:0},coarse:{tolerance:1.5},fine:{tolerance:.12},
  sparse:{density:1},dense:{density:100},rough:{variation:100},smooth:{variation:1},other:{seed:42},
  minimum:{seed:0,density:1,variation:1},maximum:{seed:99999,density:100,variation:100},
  ...Object.fromEntries(Array.from({length:16},(_,i)=>['trial-'+i,{seed:101+i*149,density:18+5*i,variation:96-5*i}]))};
const rows=[];
for(const [id,opts] of Object.entries(cases)){
  const r=recipe(opts), a=run(r), repeat=run(r);
  assert.deepEqual(a,repeat);
  const row={id,recipe:r,stages:{}};
  for(const [name,{svg,metrics,fields}] of Object.entries(a)){
    assert(!/NaN|Infinity|<script|undefined/.test(svg) && svg.includes('viewBox="0 0 960 640"'));
    assert(Object.values(metrics).every(Number.isFinite));
    assert(fields.every(([x,y])=>x>=0 && y>=0 && x<=960 && y<=640));
    row.stages[name]={...metrics,bytes:Buffer.byteLength(svg),sha256:hash(svg)};
    if(custom || ['master','loose','other'].includes(id)){
      fs.writeFileSync(path.join(dir,id+'-'+name+'.svg'),svg);
      if(name!=='tide')fs.writeFileSync(path.join(dir,id+'-'+name+'-sites.json'),JSON.stringify(fields));
      fs.writeFileSync(path.join(dir,id+'.json'),JSON.stringify(r,null,2));
    }
  }
  assert(a.tide.metrics.maxError<=r.tolerance+1e-6);
  if(r.linked)assert(a.glass.metrics.imported>0);
  if(!custom && ['raw','fine','coarse'].includes(id)) for(const n of ['relief','glass']) assert.equal(rows[0].stages[n].sha256,row.stages[n].sha256);
  rows.push(row);
}
if(!custom){
 for(const bad of [{seed:-1},{version:2},{density:1.1},{variation:101},{linked:1},{fields:[]},{tolerance:NaN},null])assert.throws(()=>recipe(bad));
 assert.equal(rows[0].stages.relief.sha256, rows[1].stages.relief.sha256);
 for(const n of ['glass','tide'])assert.notEqual(rows[0].stages[n].sha256,rows[1].stages[n].sha256);
 assert.equal(rows[2].stages.tide.removedPct,0);
 assert(rows[0].stages.tide.output<rows[2].stages.tide.output);
}
fs.writeFileSync(path.join(dir,'report.json'),JSON.stringify(rows,null,2));
console.table(rows.slice(0,6).map(({id,stages:s})=>({id,samples:s.relief.samples,imported:s.glass.imported,triangles:s.glass.triangles,...s.tide,sha256:undefined})));
console.log(rows.length+' cases replayed twice');
