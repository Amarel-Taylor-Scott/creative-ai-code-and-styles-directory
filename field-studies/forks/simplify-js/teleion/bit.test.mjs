import test from 'node:test';
import assert from 'node:assert/strict';
import {generate,thin} from './bit.mjs';
test('endpoints and source order are preserved',()=>{
 const p=[{x:0,y:1},{x:2,y:1.1},{x:4,y:1}];
 assert.deepEqual(thin(p,.15).reduced,[p[0],p[2]]);
 assert.deepEqual(thin(p,.01).reduced,p);
});
test('bounds, replay and centroid sensitivity',()=>{
 const a=generate(),b=generate({fields:[[50,50]]});
 assert.equal(a.svg,generate().svg);assert.notEqual(a.svg,b.svg);
 assert.ok(a.metrics.maxError<=.4 && a.metrics.removedPct>80);
 assert.equal(generate({tolerance:0}).metrics.removedPct,0);
 for(const v of [{seed:-1},{density:101},{fields:[[0,NaN]]},{variation:3.2},{tolerance:Infinity}])
   assert.throws(()=>generate(v),RangeError);
});
