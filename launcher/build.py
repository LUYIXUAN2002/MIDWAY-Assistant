from struct import pack,unpack_from
from pathlib import Path
dlls=[('KERNEL32',['GetModuleFileNameW','GetFileAttributesW','ExitProcess'],['module','attrs','quit']),('SHELL32',['ShellExecuteW'],['launch']),('USER32',['MessageBoxW'],['alert'])]
b=bytearray(80)
def add(x,a=2):
 b.extend(bytes(-len(b)%a));p=len(b);b.extend(x);return p+0x6000
with open('data.s','w') as f:
 print('.section .idata$2,"aw"\nbase:',file=f)
 for j,(dll,names,syms) in enumerate(dlls):
  dn=add((dll+'.dll').encode()+b'\0')
  table=b''.join(pack('<Q',add(b'\0\0'+n.encode()+b'\0')) for n in names)+bytes(8)
  ilt=add(table,8);iat=add(table,8)
  b[20*j:20*j+20]=pack('<5I',ilt,0,0,dn,iat)
  for k,s in enumerate(syms): print(f'.global {s}\n.set {s},base+{iat-24576+8*k}',file=f)
 print('.incbin "imports"\n.section .rsrc,"a"\n.incbin "resources"',file=f)
Path('imports').write_bytes(b)
ico=Path('../Files/MIDWAY Assistant.ico').read_bytes()
count=unpack_from('<H',ico,4)[0];group=ico[:6];items={}
for i in range(count):
 p=6+i*16;size,off=unpack_from('<II',ico,p+8)
 group+=ico[p:p+12]+pack('<H',i+1)
 items[i+1]={1033:ico[off:off+size]}
b=bytearray()
def tree(d):
 pos=len(b)
 if isinstance(d,bytes):
  b.extend(pack('<4I',0x7000+pos+16,len(d),0,0)+d);b.extend(bytes(-len(b)%4));return pos
 b.extend(pack('<IIHHHH',0,0,0,0,0,len(d))+bytes(8*len(d)))
 for i,(key,val) in enumerate(d.items()):
  child=tree(val);p=pos+16+8*i;b[p:p+8]=pack('<II',key,child)
 return pos|0x80000000
tree({3:items,14:{1:{1033:group}}})
Path('resources').write_bytes(b)
