import random, math
def sim(sig, n=20000, h=24, stop=0.6, seed=1):
    r=random.Random(seed); x2=st=0; pnl=0
    for _ in range(n):
        p=1.0; hit=None
        for _ in range(h):
            p*=math.exp(r.gauss(-sig*sig/2,sig))   # martingale: no edge
            if p>=2: hit='x2';break
            if p<=stop: hit='st';break
        if hit=='x2': x2+=1; pnl+=1
        elif hit=='st': st+=1; pnl+=stop-1
        else: pnl+=p-1
    return x2/n, st/n, pnl/n
for s in (0.06,0.12,0.20): print(s, [round(v,3) for v in sim(s)])
