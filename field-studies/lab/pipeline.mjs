import {generate as terrain} from '../forks/FastNoiseLite/teleion/bit.mjs';
import {generate as mosaic} from '../forks/delaunator/teleion/bit.mjs';
import {generate as print} from '../forks/simplify-js/teleion/bit.mjs';
export const defaults = {version:1,seed:17,density:52,variation:55,tolerance:.4,linked:true};
export function recipe(raw) {
  if(!raw || typeof raw!=='object' || Array.isArray(raw) || Object.keys(raw).some(k=>!Object.hasOwn(defaults,k)))
    throw TypeError('Unexpected recipe fields');
  const r={...defaults,...raw};
  if(r.version!==1 || typeof r.linked!=='boolean'||!Number.isFinite(r.tolerance)||r.tolerance<0||r.tolerance>2)
    throw RangeError('Expected version 1, a linked boolean and a tolerance from 0 to 2');
  for(const [k,min,max] of [['seed',0,99999],['density',1,100],['variation',1,100]]){
    if(!Number.isInteger(r[k])||r[k]<min||r[k]>max) throw RangeError(k+' must be an integer from '+min+' to '+max);
  }
  return r;
}
export function run(raw={}) {
  const r=recipe(raw);
  const relief=terrain(r);
  const glass=mosaic({...r,fields:r.linked?relief.fields:[]});
  const tide=print({...r,fields:r.linked?glass.fields:[]});
  return {relief,glass,tide};
}
