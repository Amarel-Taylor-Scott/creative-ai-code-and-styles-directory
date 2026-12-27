import {run,defaults,recipe} from './pipeline.mjs';
const $=s=>document.getElementById(s);
const stages=['relief','glass','tide'];
let active='glass', state, outputs, timer;
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:6});
const download=(name,content,type)=>{
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([content],{type}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
};
function select(name){
  active=name;
  for (const s of stages)$(s).setAttribute('aria-pressed',String(s===active));
  $('save').textContent='Save '+name+' SVG ↓';
  $('focus').innerHTML=outputs[name].svg;
  const m=outputs[name].metrics;
  $('metrics').textContent=Object.entries(m).map(([k,v])=>fmt(v)+' '+({maxError:'max deviation',removedPct:'% removed',input:'original points',output:'kept points',imported:'imported sites'}[k]||k)).join('   ·   ');
  $('explain').textContent={
    relief:'FastNoiseLite creates a height field. Marching squares traces its contours and samples evenly spaced regions.',
    glass:state.linked?'Delaunator combines terrain samples with landmarks. It skips nearby sites to avoid crowding, then returns triangle centers.':'Delaunator uses landmark geometry and its own seeded point sampler. No terrain samples enter the mosaic.',
    tide:(state.linked?'The density of triangle centers bends each pen stroke. ':'The pen strokes use a seeded wave with no incoming points. ')+'Simplify.js thins each line. The maximum deviation is measured in drawing units.'
  }[name];
}
function draw(values){
  clearTimeout(timer);
  try{
    const r=recipe(values);
    const next=run(r);
    state=r;outputs=next;
    for(const k of ['seed','density','variation','tolerance']){
      $(k).value=r[k];if($(k+'Out'))$(k+'Out').textContent=r[k];
    }
    $('linked').checked=r.linked;
    for (const s of stages)$(s).querySelector('div').innerHTML=outputs[s].svg;
    $('chain').textContent=r.linked?outputs.relief.fields.length+' samples → '+outputs.glass.metrics.imported+' accepted → '+outputs.glass.fields.length+' centers':'Independent sketches · same controls';
    $('error').textContent='';select(active);
  }catch(e){$('error').textContent='Showing last valid result. '+e.message;}
}
function read(){
  const v={linked:$('linked').checked};
  for(const k of ['seed','density','variation','tolerance'])v[k]=$(k).valueAsNumber;
  return v;
}
$('controls').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>draw(read()),95)};
for (const s of stages)$(s).onclick=()=>select(s);
$('next').onclick=()=>draw({...state,seed:(state.seed+1)%100000});
$('reset').onclick=()=>draw(defaults);
$('save').onclick=()=>download(active+'-'+state.seed+'.svg',outputs[active].svg,'image/svg+xml');
$('recipe').onclick=()=>download('recipe-'+state.seed+'.json',JSON.stringify(state,null,2),'application/json');
$('data').onclick=()=>download('fields-'+state.seed+'.json',JSON.stringify({recipe:state,samples:outputs.relief.fields,centers:outputs.glass.fields,metrics:Object.fromEntries(stages.map(k=>[k,outputs[k].metrics]))}),'application/json');
$('file').onchange=async e=>{
  const f=e.target.files[0];
  try{if(f){if(f.size>5000)throw Error('Select a small JSON recipe');draw(JSON.parse(await f.text()))}}
  catch(err){$('error').textContent='Unable to load recipe. '+err.message}
  e.target.value='';
};
$('load').onclick=()=>$('file').click();
$('compare').onclick=()=>draw({...state,linked:!state.linked});
$('other').onclick=()=>draw({...defaults,seed:42});
$('filter').oninput=e=>{
  const terms=e.target.value.toLowerCase().trim().split(/\s+/);let n=0;
  for(const el of document.querySelectorAll('#catalog article')){
    el.hidden=!terms.every(term=>el.textContent.toLowerCase().includes(term)); if(!el.hidden)n++;
  }
  $('count').textContent=n+' / 65';
};
draw(defaults);
