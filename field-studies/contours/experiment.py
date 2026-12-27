# /// script
# requires-python = ">=3.11"
# dependencies = ["vsketch==1.2.0"]
# ///
"""Run with uv run experiment.py. Compares generated coordinates in memory and writes SVGs."""
import math, pathlib, hashlib, json, importlib.metadata, platform
import vsketch
out=pathlib.Path(__file__).resolve().parent/"samples"
out.mkdir(exist_ok=True)
def render(seed,twist,name):
    v=vsketch.Vsketch()
    v.size("400px","300px",center=False)
    v.randomSeed(seed)
    harmonics=[(n,v.random(0,math.tau),v.random(.035,.105)) for n in (2,3,5,7)]
    for i in range(54):
        t=i/53
        xs,ys=[],[]
        for j in range(361):
            theta=math.tau*j/360
            r=(27+82*t)*(1+sum(amp*math.sin(n*(theta-t*twist)+phase) for n,phase,amp in harmonics))
            xs.append(200+r*1.28*math.cos(theta))
            ys.append(150+r*.97*math.sin(theta))
        v.polygon(xs,ys)
    coords=b"".join(line.astype('<c16').tobytes() for line in v.document.layers[1])
    v.save(str(out/(name+".svg")))
    return dict(name=name,seed=seed,twist=twist,lines=len(v.document.layers[1]),sha256=hashlib.sha256(coords).hexdigest())
results=[render(17,.45,'baseline'),render(17,.45,'repeat'),render(17,1.45,'parameter'),render(93,.45,'seed')]
assert results[0]['sha256']==results[1]['sha256']
assert len(set(row['sha256'] for row in results))==3
report=dict(python=platform.python_version(),vsketch=importlib.metadata.version("vsketch"),comparison='SHA-256 of ordered path coordinates before SVG export, within one Python process',results=results)
(out/'results.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
