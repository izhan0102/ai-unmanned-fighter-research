"""Check bounds by enumerating every pair of binary histories up to eight time bins."""
from pathlib import Path
import json
def check():
    pairs=cells=0
    for n in range(1,9):
        seen={}
        for u in range(1<<n):
            for a in range(1<<n):
                pairs+=1
                seen.setdefault((u.bit_count(),a.bit_count()),set()).add((u&a).bit_count())
        for (u,a),values in seen.items():
            cells+=1
            assert values==set(range(max(0,u+a-n),min(u,a)+1))
    return dict(pairs=pairs,marginal_combinations=cells,largest_grid=8,illustrative_minutes=dict(window=60,unoccupied=40,authority=30,minimum=10,maximum=30))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    print(json.dumps(check(),indent=2))
