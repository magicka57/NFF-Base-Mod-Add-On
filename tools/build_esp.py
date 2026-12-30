"""Builds nwsFF_MoreHomeBases.esp from NFF's own records.
usage: build_esp.py <nwsFollowerFramework.esp> <out.esp> <extra bases exposed>"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from esp import load
src,out,EXTRA=sys.argv[1],sys.argv[2],int(sys.argv[3])
assert 1<=EXTRA<=108
raw=open(src,'rb').read()
R={r[1]:r for r in load(src)}
u32=lambda v:struct.pack('<I',v)
ME=0x06000000                       # own index (after 6 masters)
HOME,WORK,PLAY=0x810,0x880,0x900    # stable IDs: room for 108 of each
TMPL,PKG=0x980,0x990
TPL=0x05406D36;SRCPKG=0x050CE38F;QUEST=0x050CE392;FAC=0x050CBBF1;CELL=0x0545390D
def sub(s,b):
  if len(b)>0xffff:return b'XXXX\x04\0'+u32(len(b))+s.encode()+b'\0\0'+b
  return s.encode()+struct.pack('<H',len(b))+b
def rec(t,fid,fl,S,ver=44):
  fl&=~0x40000                    # we always write uncompressed
  d=b''.join(sub(*x) for x in S);return t.encode()+struct.pack('<IIIIHH',len(d),fl,fid,0,ver,0)+d
def grp(label,ty,body):
  return b'GRUP'+struct.pack('<I',24+len(body))+label+struct.pack('<iII',ty,0,0)+body
ms=lambda i,k:list(struct.unpack('<I',i))[k]
old={}                              # NFF base 11..20 marker -> (kind, slot 0..9)
q=R[QUEST][3]
hm=[0x05406D17,0x05406D18,0x05406D19,0x05406D1B,0x05406D1C,0x05406D1D,0x05406D1E,0x05406D1F,0x05406D20,0x05406D21]
for i,f in enumerate(hm):old[f]=(HOME,i)
for i in range(10):old[0x05406D22+i]=(WORK,i);old[0x05406D2C+i]=(PLAY,i)
groups=(EXTRA+9)//10
nmark=min(groups*10,108)
def remap(S,g):
  o=[];i=0;swapped=0
  while i<len(S):
    s,b=S[i]
    if s=='PLDT':
      ty,ref,rad=struct.unpack('<iIi',b[:12])
      if ref in old:
        k,n=old[ref];n=min(g*10+n,nmark-1);b=struct.pack('<iIi',ty,ME|k+n,rad)+b[12:];swapped+=1
    if s=='CTDA':
      fn,=struct.unpack_from('<H',b,8);p1,=struct.unpack_from('<I',b,12)
      if fn==73:
        assert p1==FAC
        v,=struct.unpack_from('<f',b,4);b=b[:4]+struct.pack('<f',v+10+g*10)+b[8:]
      if fn==629:                   # work/relax "is set" switch -> "marker is enabled"
        n2,nm=S[i+1];assert n2=='CIS2' and p1==QUEST
        nm=nm.rstrip(b'\0').decode();k=WORK if 'Work' in nm else PLAY;n=int(nm.split('_')[1])-10
        n=min(g*10+n,nmark-1)
        assert b[0]>>5==0 and struct.unpack_from('<f',b,4)[0]==1.0
        b=bytes([b[0]&1,0,0,0])+struct.pack('<fHHIIIIi',0.0,35,0,0,0,2,ME|k+n,-1)
        o.append((s,b));i+=2;continue
    o.append((s,b));i+=1
  assert swapped==30,swapped
  return o
E_=lambda n:('EDID',n.encode()+b'\0')
# --- form lists (only the exposed bases)
fl=b''
for fid,nm,b in((0x800,'nwsHBXHomeMarkers',HOME),(0x801,'nwsHBXWorkMarkers',WORK),(0x802,'nwsHBXPlayMarkers',PLAY)):
  fl+=rec('FLST',ME|fid,0,[E_(nm)]+[('LNAM',u32(ME|b+i)) for i in range(EXTRA)])
# --- packages
pk=b''
for g in range(groups):
  T=remap(R[TPL][3],g);T[0]=E_('nwsHBXHomeTMP%d'%(30+10*g));pk+=rec('PACK',ME|TMPL+g,0,T)
  P=remap(R[SRCPKG][3],g);P[0]=E_('nwsHBXHomePackage%d'%(30+10*g))
  P=[(s,b[:4]+u32(ME|TMPL+g)+b[8:]) if s=='PKCU' else (s,b) for s,b in P]
  pk+=rec('PACK',ME|PKG+g,0,P)
# --- faction override: more ranks
F=[x for x in R[FAC][3]];last=max(i for i,x in enumerate(F) if x[0]=='RNAM')
F[last+1:last+1]=[('RNAM',u32(20+i)) for i in range(EXTRA)]
fac=rec('FACT',FAC,R[FAC][2],F)
# --- quest override: new packages go first, highest group first
Q=[];prev=None
for s,b in q:
  if s=='ALPC' and prev!='ALPC':
    for g in reversed(range(groups)):Q.append(('ALPC',u32(ME|PKG+g)))
  Q.append((s,b));prev=s
qu=rec('QUST',QUEST,R[QUEST][2],Q)
# --- markers in NFF's own holding cell
base=[x for x in R[0x05406D17][3]];mk=b''
for k,nm,fl_ in((HOME,'Home',0x40000400),(WORK,'Work',0x40000C00),(PLAY,'Play',0x40000C00)):  # work/relax start disabled
  for i in range(nmark):mk+=rec('REFR',ME|k+i,fl_,[E_('nwsHBX_%s_%d'%(nm,21+i))]+base[1:])
ce=R[CELL];path=ce[4]
body=rec('CELL',CELL,ce[2],ce[3])+grp(u32(CELL),6,grp(u32(CELL),8,mk))
cell=grp(b'CELL',0,grp(path[1][0],2,grp(path[2][0],3,body)))
tops=grp(b'FACT',0,fac)+cell+grp(b'QUST',0,qu)+grp(b'PACK',0,pk)+grp(b'FLST',0,fl)
def count(d,o,e):
  n=0
  while o<e:
    sz,=struct.unpack_from('<I',d,o+4);n+=1
    if d[o:o+4]==b'GRUP':n+=count(d,o+24,o+sz);o+=sz
    else:o+=24+sz
  return n
hd=[('HEDR',struct.pack('<fII',1.70,count(tops,0,len(tops)),0xA00)),('CNAM',b'NFF add-on; original records by Netherworks\0')]
for m in('Skyrim.esm','Update.esm','Dawnguard.esm','HearthFires.esm','Dragonborn.esm','nwsFollowerFramework.esp'):hd+=[('MAST',m.encode()+b'\0'),('DATA',b'\0'*8)]
open(out,'wb').write(rec('TES4',0,0x200,hd)+tops);print(out,'groups',groups,'markers',nmark*3)
