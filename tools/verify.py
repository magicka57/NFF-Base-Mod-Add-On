"""Checks the built plugin: every base must lead to its own markers.
usage: verify.py <nwsFollowerFramework.esp> <built.esp> <extra bases>"""
import sys,os,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from esp import *
A={r[1]:r for r in load(sys.argv[1])};R=load(sys.argv[2]);N=int(sys.argv[3]);B={r[1]:r for r in R};G=(N+9)//10
new=[f for f in B if f>>24==6];assert len(B)==len(R) and all(0x800<=f&0xffffff<=0xfff for f in new)
print(collections.Counter(r[0] for r in R),'new',len(new),'overrides',[hex(f) for f in B if 0<f<0x06000000])
# every 06 ref resolves
for r in R:
  for s,b in r[3]:
    refs=[]
    if s in('LNAM','ALPC'):refs=[struct.unpack('<I',b)[0]]
    if s=='PLDT':refs=[struct.unpack_from('<I',b,4)[0]]
    if s=='PKCU':refs=[struct.unpack_from('<I',b,4)[0]]
    if s=='CTDA':refs=[struct.unpack_from('<I',b,o)[0] for o in(12,24)]
    for f in refs:
      if f>>24==6:assert f in B,(hex(r[1]),s,hex(f))
      elif f>>24==5:assert f in A,hex(f)
def pick(rank): # which package runs for a base index, first match wins
  q=[struct.unpack('<I',b)[0] for s,b in B[0x050CE392][3] if s=='ALPC'][:G+2]
  for p in q:
    S=(B.get(p) or A[p])[3];ok=True
    for s,b in S:
      if s=='CTDA' and struct.unpack_from('<H',b,8)[0]==73:ok&=rank>=struct.unpack_from('<f',b,4)[0]
    if ok:return p
def loc(rank):
  p=pick(rank);S=(B.get(p) or A[p])[3];t=struct.unpack_from('<I',dict(S)['PKCU'],4)[0];T=(B.get(t) or A[t])[3]
  un=[b[0] for s,b in S if s=='UNAM'];pl=[struct.unpack_from('<I',b,4)[0] for s,b in S if s=='PLDT'];m=dict(zip(un,pl))
  on=False;home=set();fl=set()
  for i,(s,b) in enumerate(T):
    if s=='CTDA' and struct.unpack_from('<H',b,8)[0]==73:on=struct.unpack_from('<f',b,4)[0]==rank
    if on and s=='PKC2' and b[0] in m:home.add(m[b[0]])
    if on and s=='CTDA' and struct.unpack_from('<H',b,8)[0]==35:fl.add(struct.unpack_from('<I',b,24)[0])
  return home,fl
nm=lambda f:edid((B.get(f) or A[f])[3])
for k in range(20+N):
  h,fl=loc(k);n=sorted(nm(x) for x in h)
  want=[('nwsFF_hb%s_%02d' if k<20 else 'nwsHBX_%s_%d')%(x,k+1) for x in('Home','Play','Work')]
  assert n==sorted(want),(k,n)
  if k>=20:assert sorted(map(nm,fl))==sorted(want[1:]),(k,fl)
print('all',20+N,'bases route to exactly their own home/work/relax markers')
QA,QB=A[0x050CE392][3],B[0x050CE392][3];assert [x for x in QB if not(x[0]=='ALPC' and x[1][3]==6)]==QA;print('quest unchanged apart from',len(QB)-len(QA),'package entries')
