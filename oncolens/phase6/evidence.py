"""Reanalyze aggregate published review counts and summarize the two OOF audits."""
from scipy.stats import fisher_exact, chi2_contingency
import pandas as pd
import numpy as np
# https://pmc.ncbi.nlm.nih.gov/articles/PMC7979605/ table 1
for name,totals,missed in [
    ('Review density',[810,415],[178,88]),
    # PMC8043922 table 2. Interval cancers only, grades 1-3 with grade known.
    ('Interval grade',[26+43+30,137+116+109,143+90+78],[30,109,78])]:
    a=np.array([missed,np.subtract(totals,missed)]).T
    print(name,a.tolist(),'fraction',np.round(a[:,0]/a.sum(1),4))
    print(fisher_exact(a) if len(a)==2 else chi2_contingency(a)[:3])
s=pd.read_csv('clustering.csv')
d=s[s.seed.notna()]
assert len(d)==480
for (name,t,k),x in d.groupby(['source','target','grouping']):
    assert len(x)==30 and x.seed.nunique()==30
    print(name,t,k,'one / all / median malignant / median concentration tail',
          (x.occupied==1).sum(),(x.occupied==x.groups).sum(),x.malignant.median(),x['tail'].median())
    if k in ("kmeans4","pc_quartile"):
        print('seed zero',x.iloc[0].breakdown)
