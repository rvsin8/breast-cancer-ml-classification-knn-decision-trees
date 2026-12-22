import pandas as pd
import numpy as np
s=pd.read_csv('splits.csv')
t=pd.read_csv('traces.csv')
assert len(s)==1080 and len(t)==540
assert not s.duplicated(['cohort','seed','rule','pct']).any()
k=['cohort','pct','seed']
b=s[s.rule=='negative'].set_index(k).FN
s['diff']=s.FN-b.loc[pd.MultiIndex.from_frame(s[k])].to_numpy()
assert ((s[s.rule=='borderline']['diff']>=0).all())
g=s.groupby(['cohort','pct','slots','rule'])
z=g.agg(initial=('initial_FN','mean'),FN=('FN','mean'),FP=('FP','mean'),deep=('initial_deep','mean'),caught=('reviewed_deep','mean'),delta=('diff','mean'),better=('diff',lambda v:(v<0).sum()),same=('diff',lambda v:(v==0).sum()),worse=('diff',lambda v:(v>0).sum()))
print(z.round(2))
z.round(5).to_csv('summary.csv')
print(t[t.rule=='combined'].groupby('row').median(numeric_only=True).round(3))
print(t.groupby(['row','rule'])['rank'].agg(['min','median','max',lambda x:(x<=40).sum(),lambda x:(x<=68).sum()]))
a=t[t.rule=='combined']
print('Maximum agreement bound', (a.score+np.sqrt(2)*a.spread).groupby(a.row).max())
assert (a.score+np.sqrt(2)*a.spread < .264).all()
assert (s.FN>=0).all() and (s.FN<=s.initial_FN).all()
assert (s.reviewed_deep<=s.initial_deep).all()
assert (s.groupby(k).slots.nunique()==1).all()
assert ((s[s.rule!='borderline'].FN+s[s.rule!='borderline'].malignant_review)==s[s.rule!='borderline'].initial_FN).all()
