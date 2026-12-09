import numpy as np
from scipy.stats import norm
rng=np.random.default_rng(0)
def woolf(kc_t,ks_t,kc_u,ks_u,n):
    def lor(kc,ks):
        a,b,c,d=kc+.5,n-kc+.5,ks+.5,n-ks+.5
        return np.log(a*d/(b*c)), 1/a+1/b+1/c+1/d
    l1,v1=lor(kc_t,ks_t); l2,v2=lor(kc_u,ks_u)
    z=(l1-l2)/np.sqrt(v1+v2)
    return 1-norm.cdf(z)
def power(pct,pst,pcu,psu,n,alpha,reps=20000):
    kc_t=rng.binomial(n,pct,reps); ks_t=rng.binomial(n,pst,reps); kc_u=rng.binomial(n,pcu,reps); ks_u=rng.binomial(n,psu,reps)
    p=woolf(kc_t,ks_t,kc_u,ks_u,n)
    return (p<alpha).mean()
for n in (60,90,120):
  for (lab,pct,pst,pcu,psu) in [("half 60->10, u 60->35",.6,.1,.6,.35),("full renewal",.6,.1,.6,.6),("context-general (null)",.6,.1,.6,.1),
                                ("weaker 60->25, half u 60->42.5",.6,.25,.6,.425),("alone base 40: R half",.6,.1,.4,.4*(1-0.833/2)),("alone null R same",.6,.1,.4,.4*(1-.833))]:
    print(n, lab, "alpha .05:", round(power(pct,pst,pcu,psu,n,.05),3), " alpha .0167:", round(power(pct,pst,pcu,psu,n,.05/3),3))
