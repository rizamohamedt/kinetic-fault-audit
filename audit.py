"""Exact retrospective diagnosis ceilings for public Kinetic predictions. Python 3.10+."""
import csv, hashlib, io, itertools, json, sys, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REV = "5a5d8894067be5e667ab656997c3273d9aa8b311"
URL = f"https://raw.githubusercontent.com/rizamohamedt/kinetic/{REV}/diagnosis/aursad/"
MODELS = ["phase", "kernel", "temporal", "knot", "trio"]
LABEL = {"Normal":"N", "Damaged screw":"D", "Extra part":"E", "Missing screw":"M"}
HASH = {
    "kernel": "95f2c9045087cedc42cafa093a76969e33dd2df6df604e7f84f5b0525adc35c5",
    "knot": "24b50d69845c4d46bf5de4b162f71de7a46bc96eddf05eb39a88925df25f03b5",
    "phase": "457fae55392ac9968b63b5780e957029abd9b9c31ffd3741b9b7c863ffde2528",
    "split": "3f5107265b32dae23dad161c7ceca89ed2e8be6fd128f2ac0d57fd051afa20ae",
    "temporal": "0ec0b9cb3c5c21e1130550ffb0cb0f2fa27d37925db28c4786ea69a96c8eb497",
    "trio": "7a8a90972c3e46a67b33c164b12aea91637161d0811511e80a27575446b491cd",
}

def read(name):
    if len(sys.argv)>1:
        raw = (Path(sys.argv[1]) / (name+".csv")).read_bytes()
    else:
        with urllib.request.urlopen(URL + name+".csv", timeout=45) as f:
            raw = f.read()
    if hashlib.sha256(raw).hexdigest() != HASH[name]:
        raise ValueError("Unexpected data in " + name)
    return list(csv.DictReader(io.StringIO(raw.decode())))

def load():
    split = read("split")
    assert len(split) == len(set(r["episode"] for r in split)) == 2045
    test = {r["episode"]:r["label"] for r in split if r["role"] == "test"}
    assert len(test) == 376
    labels = {}
    for name in MODELS:
        rows = read(name)
        assert len(rows)==len(test) and {r["episode"]:r["truth"] for r in rows} == test
        labels[name] = {r["episode"]:LABEL[r["prediction"]] for r in rows}
    pairs = [("".join(labels[m][e] for m in MODELS), LABEL[y]) for e,y in test.items()]
    assert Counter(y for _,y in pairs)==dict(N=270,D=34,E=23,M=49)
    return pairs

def groups(pairs, key):
    out = defaultdict(Counter)
    for signature,truth in pairs:
        out[key(signature)][truth]+=1
    return dict(sorted(out.items()))

def frontier(g, budget=270):
    # A group must have one output. Alerting costs all of its normal examples.
    best = [0]*(budget+1)
    for counts in g.values():
        cost, gain = counts["N"], max(counts[x] for x in "DEM")
        best = [max(v, best[b-cost]+gain) if b>=cost else v for b,v in enumerate(best)]
    return best

def exhaustive(g, budget=17):
    # Independent subset enumeration, including the empty set.
    options=[(c["N"],max(c[x] for x in "DEM")) for c in g.values() if c["N"]<=budget]
    out=[0]*(budget+1)
    for flags in itertools.product((0,1),repeat=len(options)):
        cost=sum(item[0] for item,k in zip(options,flags) if k)
        if cost<=budget:
            out[cost]=max(out[cost],sum(item[1] for item,k in zip(options,flags) if k))
    return list(itertools.accumulate(out,max))

def score(pairs, rule):
    counts = Counter((y,rule(s)) for s,y in pairs)
    correct=[counts[x,x] for x in "DEM"]
    return dict(damage=correct[0],extra=correct[1],missing=correct[2],
                exact=sum(correct),false_alarms=270-counts["N","N"],
                flagged=106-sum(counts[y,"N"] for y in "DEM"))

def main():
    pairs=load()
    results={m:score(pairs,lambda s:s[j]) for j,m in enumerate(MODELS)}
    for k in (2,3,4,5):
        results["agreement"+str(k)]=score(pairs,lambda s:next((x for x in "DEM" if s.count(x)>=k),"N"))
    full=groups(pairs,lambda s:s)
    hist=groups(pairs,lambda s:''.join(sorted(s)))
    budgets=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,270]
    curves={}
    for name,g in (("identity",full),("counts",hist)):
        values=frontier(g)
        assert exhaustive(g)==values[:18]
        curves[name]=[values[b] for b in budgets]
    subsets={}
    for n in range(1,6):
        for cols in itertools.combinations(range(5),n):
            g=groups(pairs,lambda s:''.join(s[j] for j in cols))
            subsets["+".join(MODELS[j] for j in cols)]=frontier(g,3)[3]
    out=dict(models=MODELS,results=results,patterns=full,budgets=budgets,ceilings=curves,
             count_patterns=len(hist),subset_ceiling_at_three=subsets)
    print(json.dumps(out,indent=2))
if __name__=="__main__":
    main()
