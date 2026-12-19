typedef unsigned short W;
typedef unsigned long long U;
extern unsigned (*module)(void*, W*, unsigned);
extern unsigned (*attrs)(W*);
extern long long (*launch)(void*,const W*,W*,void*,W*,int);
extern int (*alert)(void*,const W*,const W*,unsigned);
extern void (*quit)(unsigned);
static W dir[1024],file[1024];
void entry(void){
 unsigned n=module(0,dir,1024);
 if(n && n<990){
  while(n && dir[n-1]!='\\') --n;
  if(n){
   for(unsigned i=0;i<n;i++) file[i]=dir[i];
   const W *s=L"Files\\run.cmd";
   for(unsigned i=0;s[i];i++) file[n+i]=s[i];
   dir[n]=0;
   if(attrs(file)!=0xffffffff && launch(0,L"open",file,0,dir,1)>32) quit(0);
  }
 }
 alert(0,L"Please extract the entire ZIP and keep the Files folder next to MIDWAY Assistant.exe.\n请完整解压压缩包，并将 Files 文件夹与 MIDWAY Assistant.exe 放在同一目录下。",L"MIDWAY Assistant",16);
 quit(1);
}
