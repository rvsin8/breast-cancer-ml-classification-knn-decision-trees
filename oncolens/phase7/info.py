"""Exact discovery counts. Logarithms in displayed information costs use floats."""
from fractions import Fraction as F
from math import comb,log2
from itertools import combinations

def C(n,k):
    return comb(n,k) if 0<=k<=n else 0

def law(m,n,k,r,b):
    assert 1<=r<=k<=n and m>=1 and 0<=b<=m*n
    # j = first marked position in active group, l = cycle slot (one-based).
    v=0
    for j in range(1,n-k+2):
        for l in range(1,m+1):
            free=min(n-j,b-m*(j-1)-l)
            if free<0: continue
            v+=sum(C(free,i)*C(n-j-free,k-1-i) for i in range(r-1,k))
    return F(v,m*comb(n,k))

def bits(a,v):
    if a<=v:return 0.
    if v==0:return float('inf')
    return sum(float(p)*log2(float(p/q)) for p,q in [(a,v),(1-a,1-v)] if p)

def hard(m,n,k,b):
    if b==0:return float('inf')
    return ((m*(n-k+1)+b-1)//b-1).bit_length()

def check():
    # Compare all deadlines to explicit enumeration and check the signal
    # on every placement using a small family of actual target searches.
    t=0
    for m in range(1,5):
        for n in range(1,8):
            for k in range(1,n+1):
                for r in range(1,k+1):
                    times=[p[r-1]+(m-1)*(p[0]-1)+l
                           for p in combinations(range(1,n+1),k) for l in range(m)]
                    for b in range(m*n+1):
                        v=law(m,n,k,r,b)
                        assert v==F(sum(u<=b for u in times),len(times))
                        t+=1
    print('Distribution comparisons',t)
    # Every labeled placement and actual relabeled cycling policy, not just
    # exchanges of abstract worlds. Check both marginals of the optimal channel.
    from itertools import permutations
    count=0
    for m,n,k in [(2,3,2),(3,4,2),(2,4,3)]:
        states=[(g,p) for g in range(m) for p in combinations(range(n),k)]
        actions=[(d,pi) for d in range(m) for pi in permutations(range(n))]
        for b in range(1,m*n+1):
            for r in range(1,k+1):
                v=law(m,n,k,r,b)
                if v==0 or v==1:continue
                for a in [(1+v)/2,F(1)]:
                    marginal=[F(0)]*len(actions)
                    for g,p in states:
                        row=win=0
                        for i,(d,pi) in enumerate(actions):
                            ranks=sorted(pi[j] for j in p)
                            ok=ranks[r-1]+1+(m-1)*ranks[0]+(g+d)%m<=b
                            prob=(a/v if ok else (1-a)/(1-v))/len(actions)
                            marginal[i]+=prob/len(states)
                            row+=prob
                            win+=ok*prob
                        assert row==1 and win==a
                    assert all(x==F(1,len(actions)) for x in marginal)
                    count+=1
    print('Exact signal matrices',count)

if __name__=='__main__':
    check()
    print('m=4 n=25 K=4.  B r baseline 95%-bits 100%-bits first-hit hard bits')
    for b in [5,10,20,40,60,80,91]:
        for r in [1,4]:
            v=law(4,25,4,r,b)
            print(b,r,round(float(v),7),round(bits(F(19,20),v),6),
                  round(bits(F(1),v),6),hard(4,25,4,b) if r==1 else '-')
    # Joint constraint. Both constraints bind when the three ratios decrease.
    v=law(4,25,4,1,20)
    w=law(4,25,4,4,20)
    p=[w,v-w,1-v]
    q=[F(3,4),F(1,5),F(1,20)]
    ratios=[a/b for a,b in zip(q,p)]
    assert ratios[0]>ratios[1]>ratios[2]>0
    print('Joint guarantee bits',sum(float(a)*log2(z) for a,z in zip(q,ratios)))
    plain=F(comb(20,4),comb(100,4))
    print('Unclustered',float(plain),bits(F(19,20),plain),bits(1,plain))
