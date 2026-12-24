"""Export exact witnesses. Run separately from the standalone audit."""
from fractions import Fraction as F
import json
from pathlib import Path
from batch import reach, solve
from check_three import candidates, lists
from three import PARTS, TABLE, window
from precision import core, bracket, arm

def table1():
    for alpha in (F(1,2), F(1,4), F(1,100), F(1,10**6), F(1,10**12)):
        yield dict(alpha=alpha,b=0,lower=alpha,upper=alpha,achieve=[0,1],exclude=[0,1])
        for b in (1,2,4,8):
            lo, hi, grid = solve(alpha,b,38)
            fail = reach(1/alpha-1, b, hi, 110, True)
            assert fail[-1] < 1
            yield dict(alpha=alpha,b=b,printed=f".{round(10**6*lo):06d}",
                       lower=lo,upper=hi,achieve=grid,exclude=fail+[F(1)])

def tree(B,t,r,negative):
    """Preorder. '+' splits at midpoint, '-' solved, i:p gives price i/2^p."""
    stack = [(max(t,1-B*t),F(1) if negative else 1+t)]
    out = []
    while stack:
        lo,hi = stack.pop()
        w = window(B,t,r,negative,lo,hi)
        if w is None:
            out.append('-')
        elif w.left <= w.right:
            for p in (16,24,32,40,56,80,128):
                i = (w.right * (1<<p))//1
                if w.left <= F(i,1<<p):
                    out.append(f"{i:x}:{p}")
                    break
            else:
                raise AssertionError(w)
        else:
            mid = (lo+hi)/2
            out.append('+')
            stack.extend([(mid,hi),(lo,mid)])
    return ' '.join(out)

def table2():
    for B,price,r0,a,b in PARTS:
        t,lo,hi,h1,h2 = TABLE[B]
        cells = {}
        for right,H in ((True,h1),(False,h2)):
            code = tree(B,t,lo,right)
            pairs = [lists(F(B),t,hi,right,H,y,h)[:2]
                     for y,h in candidates(B,t,hi,right,H)]
            cells['R' if right else 'L'] = dict(H=H,leaves=code.count('+')+1,
                                               tree=code,pairs=pairs)
        print(B, [s['leaves'] for s in cells.values()],flush=True)
        yield dict(B=B,price=price,center=r0,right=a,left=b or 't',lower=lo,upper=hi,cells=cells)

def constants():
    for b in (1,2,4,8):
        for r in (1,2,3,5):
            for a in (4,12,40):
                rho = F(1,4**a)
                for free in (True, False):
                    scale = 4**r if free else 1
                    w = rho**(b+1)/scale
                    T = [w/rho**i for i in range(b+1)]
                    P = F(1) if free else 1/rho**2
                    branches = []
                    for i in range(b+1):
                        delta = (F(1,2) if i == b else F(1,2**(a*(b-i)+r))) if free else rho
                        newQ = T[i+1] if i<b else F(1)
                        floor = delta*P
                        cross = T[i]/(1-delta)
                        branches.append([delta,newQ,floor,cross,cross/min(floor,newQ)])
                    yield dict(b=b,r=r,free=free,rho=rho,w=w,T=T,P=P,branches=branches,
                               constructive=4*(T[-1]-w)/(1+T[-1])**2 if free else None)

def sweep(n,p,rho,theta,up):
    return [arm(p,rho,F(1),n,up),arm(1-p,rho,theta,n,up)]

def contractions():
    for n in range(1,17):
        p,S = core(n)
        lo,hi = bracket(S)
        lo -= F(1,2**60)
        hi += F(1,2**60)
        h = F(1,10**8)
        target = F(1,n+1)-F(1,10**6)
        yield dict(n=n,p=p,S=S,lower=lo,upper=hi,
                   below=sweep(n,p,lo,F(1),False),above=sweep(n,p,hi,F(1),True),
                   hard_p=h,hard_theta=h,hard_target=target,hard=sweep(n,h,target,h,False))

if __name__ == '__main__':
    for name,gen in [('table1',table1),('constant',constants),('range',contractions),('table2',table2)]:
        data = json.dumps(list(gen()),default=str,indent=1)
        Path(__file__).with_name(name+'.json').write_text(data+'\n')
