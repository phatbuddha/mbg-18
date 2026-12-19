"""Finite certificates refuting the reported B(17)=22 and B(18)=23.

Run with ordinary Python 3 (no dependencies; do not use -O).
Four schedules and three graph automorphisms certify the 18-vertex graph.
Suppress vertex 0 to certify the 17-vertex graph. The original vertex labels
1 through 17 are retained. The script checks, rather than searches for,
each schedule. These certificates establish upper bounds only.
"""
E = {tuple(map(int,e.split('-'))) for e in '0-1 0-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12 5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15'.split()}
def parse(s):
    return [[tuple(map(int,c.split('>'))) for c in r.split()] for r in s.split('|')]
cert = {
0: parse('0>1 | 0>2 1>3 | 2>4 3>5 | 2>6 3>7 4>8 5>9 | 2>10 3>11 4>12 5>13 8>16 9>17 6>14 7>15'),
2: parse('2>0 | 0>1 2>4 | 1>3 2>6 4>8 | 2>10 4>12 8>16 6>14 3>5 | 6>17 10>11 12>13 14>15 16>7 5>9'),
4: parse('4>2 | 4>8 2>0 | 0>1 4>12 8>16 2>6 | 1>3 2>10 12>13 16>7 6>17 | 6>14 7>15 10>11 13>5 17>9'),
8: parse('8>4 | 8>16 4>2 | 4>12 16>7 2>6 | 12>13 2>0 6>17 7>3 | 0>1 2>10 6>14 7>15 13>5 17>9 3>11')}
perms = [[(0,1),(2,3),(4,5),(6,7),(8,9),(10,11),(12,13),(14,15),(16,17)],[(4,6),(8,14),(12,17),(13,9),(16,15)],[(0,10),(1,11)]]
maps = []
for swaps in perms:
    p=list(range(18))
    for a,b in swaps: p[a],p[b]=p[b],p[a]
    assert {tuple(sorted((p[u],p[v]))) for u,v in E} == E
    maps.append(p)
while True:
    size=len(cert)
    for s, rounds in list(cert.items()):
        for p in maps: cert.setdefault(p[s], [[(p[u],p[v]) for u,v in r] for r in rounds])
    if len(cert)==size: break
def verify(E, V, s, sched):
    informed={s}
    assert len(sched)==5
    for r in sched:
        used=set(); rec=set()
        for u,v in r:
            assert u in informed and v not in informed and u not in used and v not in used
            assert tuple(sorted((u,v))) in E
            used.update([u,v]);rec.add(v)
        informed.update(rec)
    assert informed==V
assert len(E) == 22
assert len(cert)==18
for s,rounds in cert.items(): verify(E,set(range(18)),s,rounds)
print('Verified all 18 sources on original graph')
E17={e for e in E if 0 not in e}|{(1,2)}
assert len(E17) == 21
for s,rounds in sorted(cert.items()):
    if s==0: continue
    out_call=next((v for r in rounds for u,v in r if u==0),None)
    sched=[[((u,out_call) if v==0 else (u,v)) for u,v in r if u!=0 and (v!=0 or out_call is not None)] for r in rounds]
    verify(E17,set(range(1,18)),s,sched)
    print(s, ':', ' | '.join(' '.join(f'{u}>{v}' for u,v in r) or '-' for r in sched))
print('Verified all 17 sources on suppressed graph with',len(E17),'edges.')
print('Edges:', ' '.join(f'{u}-{v}' for u,v in sorted(E17)))
