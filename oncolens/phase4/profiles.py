"""Descriptive feature collisions, independent of the one-group model."""
from collections import Counter
from fractions import Fraction as F
import csv
from collections import defaultdict
counts=defaultdict(Counter)
with open('../phase3/masses.csv') as f:
    for row in csv.reader(f):
        if '?' not in row[1:]:
            counts[tuple(row[1:5])][int(row[-1])]+=1
assert len(counts)==424
mixed=[c for c in counts.values() if c[0] and c[1]]
print('Profiles, mixed profiles, mixed records, mixed malignant',
      len(counts),len(mixed),sum(sum(c.values()) for c in mixed),sum(c[1] for c in mixed))
weights=[]
for c in counts.values():
    n=sum(c.values())
    weights.extend([F(min(c[0],c[1]),n)]*n)
weights.sort(reverse=True)
for b in [0,29,58,100]:
    print('Reviews, minimax errors, decimal',b,sum(weights[b:]),round(float(sum(weights[b:])),4))
