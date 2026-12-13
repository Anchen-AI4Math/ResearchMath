"""Analyze the public snapshot archive. No source bodies or private inputs copied."""
import json, re, sys, hashlib
from pathlib import Path

root = Path(sys.argv[1])
files = {'.'.join(f.relative_to(root).with_suffix('').parts): f
         for f in root.rglob("*.lean") if ".lake" not in f.relative_to(root).parts and ".git" not in f.relative_to(root).parts}
dag = {}
for n,f in sorted(files.items()):
    data = f.read_bytes().replace(b'\r\n', b'\n')
    src = re.sub(r'/-.*?-/', '', data.decode(), flags=re.S)
    imports = re.findall(r'^(?:public |meta )*import\s+([\w.]+)', src, re.M)
    dag[n] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), imports=imports)
def closure(n, path=()):
    if n in path:
        raise ValueError("cycle: "+n)
    if n not in dag:
        return {n}
    if n not in cache:
        cache[n] = {n}.union(*(closure(k,path+(n,)) for k in dag[n]["imports"]))
    return cache[n]
cache = {}
for n in dag:
    closure(n)
selected = dict(BookRamseyWeighted="global_deficit_sum", BookRamseyCover="upperBound_of_cover",
    BookRamseyDefectQuotient="exists_realizedQuot", BookRamseyDefectDuoTransport="transport",
    WeightedEdgeCover="checkCert_sound", BookRamseyDefectPropagate="propagate",
    BookRamseyDefectPathLPCut="exclude", BookRamseyDefectPathLPMarked="refined",
    LratBitsSound="rupOk_sound", LratAdapter="unsat_of_checkBits")
data = {}
for suffix,thm in selected.items():
    n, = [m for m in dag if m.endswith('.'+suffix)]
    co = closure(n)
    src = files[n].read_text(encoding='utf8')
    start = src.index('theorem '+thm+' ')
    sig = src[start:src.index(':=',start)].strip()
    link = "https://github.com/Anchen-AI4Math/book-ramsey/blob/16ef84dd95b4cbc7cc7a1843e0a4fbdca74ca4f3/"
    data[suffix] = dict(module=n, header=sig, source=link+files[n].relative_to(root).as_posix()
        +"#L"+str(1+src[:start].count('\n')), local=sorted(co & dag.keys()),
        external=sorted(co-dag.keys()), bytes=sum(dag[x]['bytes'] for x in co & dag.keys()))
    print(suffix,len(co & dag.keys()),data[suffix]['bytes'])
Path("research/imports.json").write_text(json.dumps(dict(modules=dag,candidates=data),
    ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')
print(len(dag),sum(d['bytes'] for d in dag.values()))
