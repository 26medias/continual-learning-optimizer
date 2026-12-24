"""Standalone witness verifier. Only standard Python, no solver imports."""
from fractions import Fraction as F
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

def data(name):
    return json.loads(Path(__file__).with_name(name+'.json').read_text())

def val(a,s,t):
    # Direct ratio formula, including the flat left edge.
    d = 1-(1/a-1)*s
    if s == 0 or d > t:
        return min(a/t,1-(1-a)*(t-s)/d)
    y = max(d,min(t,(1+s)/2))
    return s/(y*(1+s-y))

def table1():
    rows = data('table1')
    assert [(F(x['alpha']),x['b']) for x in rows] == [
        (F(1,d),b) for d in (2,4,100,10**6,10**12) for b in (0,1,2,4,8)]
    for x in rows:
        a,b = F(x['alpha']),x['b']
        lo,hi = F(x['lower']),F(x['upper'])
        assert 0 <= hi-lo < F(1,10**10)
        for k in ('achieve','exclude'):
            g = list(map(F,x[k]))
            assert g[0]==0 and g[-1]==1 and len(g)==b+2
            assert all(s<t for s,t in zip(g,g[1:]))
            values = [val(a,s,t) for s,t in zip(g,g[1:])]
            if not b:
                assert values == [lo] == [hi] == [a]
            elif k=='achieve':
                assert min(values)>=lo
            else:
                # Even from the outward-rounded predecessor this endpoint fails.
                assert max(values)<hi
        if b:
            assert round(lo,6)==round(hi,6)==F(x['printed'])
    print("Table 1 verified on 25 entries",flush=True)

def dominates(Q,X,z,r,a,b):
    # Clear the positive denominator. Test the quadratic at its clipped vertex.
    assert 0<a<b<=r*Q and a+X>=0
    u = X-r*(Q+z)
    h = min(b,max(a,-u/2))
    assert h*(h+u)+r*Q*(z-X)>=0

def cover(B,t,r,right,cell):
    stack = [(max(t,1-B*t),F(1) if right else 1+t)]
    n = 0
    for token in cell['tree'].split():
        l,u = stack.pop()
        if token=='+':
            m = (l+u)/2
            stack.extend([(m,u),(l,m)])
            continue
        n += 1
        a = t/(1-l+t) if right else (1+B*(l-t))/(1+B)
        b = r*min(F(1),u)
        if token=='-':
            assert a>=b
            continue
        i,p = token.split(':')
        x = F(int(i,16),2**int(p))
        if right:
            assert l<1 and x<=a/r and x<=t+(1-r)*l*(1+t/(1-l))
            dominates(u,-t,x-t,r,a,b)
        else:
            dominates(F(1),t-l,x,r,a,b)
            dominates(u,B*t-1,B*(t-x),r,a,b)
    assert not stack and n==cell['leaves']
    return n

def reply(rows,x):
    return sum(w for w,y in rows if y>=x),sum(w*y for w,y in rows if y>=x)

def optimum(rows):
    q,v = 1,0
    for w,y in sorted(rows,key=lambda a:-a[1]):
        take = min(q,w)
        v += take*y
        q -= take
    assert not q
    return v

def obstruction(B,t,r,right,cell):
    H = F(cell['H'])
    both = set()
    bands = []
    for pair in cell['pairs']:
        xs,ys = [[(F(w),F(v)) for w,v in rows] for rows in pair]
        for rows in (xs,ys):
            assert min(w for w,_ in rows)>0 and reply(rows,min(y for _,y in rows))==(1+B,0)
            c,d = reply(rows,0),reply(rows,t)
            assert c[1]==1 and c[0]>1 and d[1]+t*(1-d[0])==H and (d[0]>1)==right
            both.add((c,d))
        assert 0<optimum(xs)<r*optimum(ys)
        # Replies are constant on each half-open gap (a,b], including ties.
        scores = sorted(set(v for _,v in xs+ys))
        diff = [(a,b) for a,b in zip(scores,scores[1:]) if reply(xs,b)!=reply(ys,b)]
        bands.append((diff[0][0],diff[-1][1]))
    assert len(both)==1 and len(bands)==2 and min(y for x,y in bands)<=max(x for x,y in bands)

def table2():
    rows = data('table2')
    assert [x['B'] for x in rows]==[1,3,9,99,9999,999999]
    n = 0
    for x in rows:
        B,t,r = x['B'],F(x['price']),F(x['center'])
        lo,hi = F(x['lower']),F(x['upper'])
        assert 0<lo<hi<1 and 0<t<1 and hi-r==r-lo==F(2,10**8)
        for side,key in [('R','right'),('L','left')]:
            cell = x['cells'][side]
            assert F(cell['H'])==(t if x[key]=='t' else F(x[key]))
            obstruction(B,t,hi,side=='R',cell)
            n += cover(B,t,lo,side=='R',cell)
        print("Table 2 verified for B =",B,flush=True)
    assert n==183225

def constants():
    rows = data('constant')
    seen = set()
    for x in rows:
        b,r,free = x['b'],x['r'],x['free']
        w,rho,P = map(F,(x['w'],x['rho'],x['P']))
        T = list(map(F,x['T']))
        seen.add((b,r,free,rho))
        assert T==[w/rho**i for i in range(b+1)]
        assert rho**(b+1)==w*(4**r if free else 1)
        assert P==(1 if free else 1/rho**2)
        assert len(x['branches'])==b+1
        for i,line in enumerate(x['branches']):
            delta,Qnew,floor,cross,bound = map(F,line)
            assert Qnew==(T[i+1] if i<b else 1)
            assert 0<delta<1 and floor==delta*P and cross*(1-delta)==T[i]
            assert cross<min(floor,Qnew) and bound*min(floor,Qnew)==cross
            if free and i==b:
                assert delta==F(1,2) and bound*4**(r-1)==rho
            else:
                assert delta**2==(Qnew if free else 1/P)
                assert bound*(1-delta)==rho and Qnew/floor<=delta
        if free:
            y = F(x['constructive'])
            assert y*(1+T[-1])**2==4*(T[-1]-w)
            assert y*4**(r-1)*(1+T[-1])**2==rho*(1-rho**b)
    assert len(rows)==len(seen)==96
    assert seen=={(b,r,f,F(1,4**a)) for b in (1,2,4,8) for r in (1,2,3,5)
                  for f in (False,True) for a in (4,12,40)}
    print('Section 4.3 verified on 96 finite states')

def sweep(n,arrows,p,r,theta,upper):
    assert len(arrows)==2 and all(len(xs)==n for xs in arrows)
    left,right = [list(map(F,xs)) for xs in arrows]
    for xs,u,t in ((left,p,F(1)),(right,1-p,theta)):
        cap = u
        for x in xs:
            if cap<=u*r:
                assert x==(u-1)*r
            else:
                # In variable d=1-theta*(s/u-r), the expression to maximize
                # is u*(r+1/theta) - (u*d/theta + r/d). Compare by squaring.
                last = 1-t*(cap/u-r)
                root2 = t*r/u
                if last**2 < root2 < 1:
                    v = u*(r+1/t)-x
                    sq = 4*u*r/t
                    assert (v<=0 or v*v<=sq) if upper else (v>=0 and v*v>=sq)
                else:
                    true = (u-1)*r if root2>=1 else cap-r/last
                    assert x>=true if upper else x<=true
            cap = x
    feasible = any(max(a,(p-1)*r)<=min(p*r,-b) for a,b in zip(left,reversed(right)))
    assert feasible==upper

def contractions():
    rows = data('range')
    assert [x['n'] for x in rows]==list(range(1,17))
    c = [0,F(2)]
    for _ in range(8):
        c.append(c[-1]+1/c[-1])
    for x in rows:
        n = x['n']
        i = (n+1)//2
        p,S,lo,hi = [F(x[k]) for k in ('p','S','lower','upper')]
        assert S==c[i]**2+c[n+1-i]**2 and p*S==c[i]**2
        assert 0<lo<hi<1 and hi-lo<F(1,10**17)
        assert (1+lo)**2>S*lo and (1+hi)**2<S*hi
        sweep(n,x['below'],p,lo,F(1),False)
        sweep(n,x['above'],p,hi,F(1),True)
        z,t,h = [F(x[k]) for k in ('hard_p','hard_theta','hard_target')]
        assert z==t==F(1,10**8) and h==F(1,n+1)-F(1,10**6)
        sweep(n,x['hard'],z,h,t,False)
    print('Section 5.1 verified on 16 sharp brackets and 16 hard states')

if __name__ == '__main__':
    table1()
    constants()
    contractions()
    table2()
