// A pen drawing with measured thinning. Coordinates use the SVG viewBox.
import simplify from '../simplify.js';

export function thin(points, tolerance) {
  if (!Number.isFinite(tolerance) || tolerance < 0) throw RangeError('Invalid tolerance');
  const reduced = tolerance === 0 ? points : simplify(points, tolerance, true);
  // Verify every sample against its own retained segment, not just any close line.
  let max = 0, j = 1;
  for (let i=1; i<points.length; i++) {
    const a=reduced[j-1], b=reduced[j], p=points[i];
    const dx=b.x-a.x, dy=b.y-a.y;
    const f=Math.max(0, Math.min(1, ((p.x-a.x)*dx+(p.y-a.y)*dy)/(dx*dx+dy*dy || 1)));
    max=Math.max(max, Math.hypot(p.x-a.x-f*dx,p.y-a.y-f*dy));
    if (p===b) j++;
  }
  if(max > tolerance+1e-7) throw Error('Path drift exceeded the requested bound');
  return {reduced,max};
}

export function generate({seed=17,density=52,variation=55,fields=[],tolerance=.4}={}){
  for(const [v,min,max] of [[seed,0,99999],[density,1,100],[variation,1,100]])
    if(!Number.isInteger(v)||v<min||v>max) throw new RangeError('Invalid controls');
  if(!Array.isArray(fields)||fields.length>500||fields.some(p=>!Array.isArray(p)||p.length!==2||
    !p.every((v,i)=>Number.isFinite(v)&&v>=0&&v<=[960,640][i]))) throw RangeError('Expected up to 500 2D samples');
  if(tolerance>2) throw RangeError('Use at most 2 units');
  const phase=((seed*2654435761)>>>0)/2**32*2*Math.PI;
  // Project centroid density onto the x axis with a smooth finite kernel.
  const influence=Array(961).fill(0);
  for(const [x,y] of fields) for(let i=Math.max(0,Math.ceil(x-72));i<=Math.min(960,x+72);i++)
    influence[i]+= (1-((i-x)/72)**2)**3 * (1-y/800);
  const scale=Math.max(1,...influence), n=38+Math.round(.94*density);
  let input=0,output=0,error=0;
  const strokes=[];
  for(let j=0;j<n;j++){
    const t=j/(n-1), points=[];
    for(let x=30;x<=930;x++){
      const r=x/960;
      const peak= Math.exp(-(((r-.53-.18*Math.sin(phase))/.175)**2));
      const hills= .5*Math.cos(r*11+phase)+.18*Math.sin(r*23+phase)+.11*Math.sin(r*39);
      const delta= (70+variation)*(.56*peak+.4*hills+.55*influence[x]/scale);
      const y=205+396*t-delta*(1-t)**1.6
        + (7+variation*.14)*Math.sin(r*13+t*6+phase)*Math.sin(t*Math.PI)
        + 5*Math.cos(t*8+r*25+phase);
      points.push({x,y:Math.round(y*100)/100});
    }
    const {reduced,max}=thin(points,tolerance);
    error=Math.max(error,max);input+=points.length;output+=reduced.length;
    if(j%2)reduced.reverse();
    const ink=t<.12?'#ba482a':t<.56?'#0e5149':'#0a3038';
    strokes.push('<polyline stroke="'+ink+'" points="'+reduced.map(p=>p.x+','+p.y).join(' ')+'"/>');
  }
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640" viewBox="0 0 960 640"><title>Tidal lines · '+seed+'</title><g fill="none" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+strokes.join('')+'</g></svg>';
  return {svg,metrics:{lines:n,input,output,removedPct:+(100*(1-output/input)).toFixed(2),maxError:+error.toFixed(6)},fields};
}
