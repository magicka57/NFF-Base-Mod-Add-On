import struct,zlib,collections
def load(p):
  d=open(p,'rb').read();R=[]
  def walk(o,end,path):
    while o<end:
      t=d[o:o+4]; sz,=struct.unpack_from('<I',d,o+4)
      if t==b'GRUP':
        walk(o+24,o+sz,path+[(d[o+8:o+12],struct.unpack_from('<i',d,o+12)[0])]);o+=sz
      else:
        fl,fid=struct.unpack_from('<II',d,o+8);b=d[o+24:o+24+sz]
        if fl&0x40000:b=zlib.decompress(b[4:])
        S=[];i=0;x=None
        while i<len(b):
          s=b[i:i+4].decode('latin1');n,=struct.unpack_from('<H',b,i+4);i+=6
          if s=='XXXX':x,=struct.unpack_from('<I',b,i);i+=n;continue
          if x is not None:n=x;x=None
          S.append((s,b[i:i+n]));i+=n
        R.append((t.decode(),fid,fl,S,path));o+=24+sz
  walk(0,len(d),[]);return R
def edid(S):
  for s,b in S:
    if s=='EDID':return b.rstrip(b'\0').decode('latin1')
def vmad(b):
  o=0
  def u(f):
    nonlocal o;v=struct.unpack_from('<'+f,b,o)[0];o+=struct.calcsize(f);return v
  def st():
    nonlocal o;n=u('H');v=b[o:o+n].decode('latin1');o+=n;return v
  ver,of,n=u('h'),u('h'),u('H')
  def val(t):
    if t==1:
      if of==2:u('H');a=u('h');return ('%08X'%u('I'),a)
      f=u('I');a=u('h');u('H');return('%08X'%f,a)
    if t==2:return st()
    if t==3:return u('i')
    if t==4:return u('f')
    if t==5:return u('B')
    return [val(t-10) for _ in range(u('I'))]
  out=[]
  for _ in range(n):
    nm=st();u('B');P={}
    for _ in range(u('H')):
      k=st();t=u('B');u('B');P[k]=val(t)
    out.append((nm,P))
  return out
