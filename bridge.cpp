#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <dirent.h>
#include <dlfcn.h>
#include <string>
#include <vector>
#include "d5_engine/d5_patch_map.h"
using namespace std;
using Bytes=vector<uint8_t>;
using Data=array<uint8_t,448>;
struct Slot { string name; Data data; };
struct Bank {string name; int start;};
static void anchor(){}
static vector<string> files(string path) {
 vector<string> out;
 if(auto d=opendir(path.c_str())){
  while(auto e=readdir(d)) if(e->d_name[0]!='.') out.emplace_back(e->d_name);
  closedir(d);
 }
 sort(out.begin(),out.end());
 return out;
}
static Bytes readfile(string path){
 Bytes b;
 if(auto f=fopen(path.c_str(),"rb")){
  fseek(f,0,SEEK_END); auto n=ftell(f); rewind(f);
  if(n>0&&n<=4194304){b.resize(n);if(fread(b.data(),1,n,f)!=size_t(n))b.clear();}
  fclose(f);
 }
 return b;
}
static unsigned crc(const Bytes& b){
 unsigned c=~0u;
 for(auto x:b){c^=x;for(int i=0;i<8;i++)c=(c>>1)^((c&1)?0xedb88320u:0);}
 return ~c;
}
static string trim(string s){
 for(auto& c:s)if((unsigned char)c<32)c=' ';
 s.erase(s.find_last_not_of(' ')+1);return s.substr(0,48);
}
// Load Roland DT1 writes into a sparse copy of internal patch memory.
static vector<Slot> decode(const Bytes& b){
 Bytes mem(64*448,255);
 bool midi=b.size()>14&&!memcmp(b.data(),"MThd",4);
 for(size_t i=0;i<b.size();i++){
  if(b[i]!=240)continue;
  size_t j=i+1,end=j;
  if(midi){
   unsigned n=0;
   while(j<b.size()&&j-i<=4){auto c=b[j++];n=n*128+(c&127);if(c<128)break;}
   end=j+n;
  }else{
   while(end<b.size()&&b[end]<128)end++;
   end++;
  }
  if(end>b.size()||end<j+10||b[end-1]!=247)continue;
  auto p=&b[j];
  if(p[0]!=65||p[2]!=20||p[3]!=18)continue;
  unsigned sum=0;
  for(size_t k=j+4;k<end-1;k++){if(b[k]>127){sum=1;break;}sum+=b[k];}
  if(sum&127)continue;
  unsigned addr=p[4]*16384+p[5]*128+p[6]-32768;
  for(size_t k=j+7;k<end-2&&addr<mem.size();k++)mem[addr++]=b[k];
  i=end-1;
 }
 vector<Slot> out;
 for(size_t i=0;i<mem.size();i+=448){
  Data p;copy_n(mem.begin()+i,448,p.begin());
  if(*max_element(p.begin(),p.end())>127||p[138]>6||p[330]>6||p[402]>8||p[414]>31)continue;
  string name;
  for(int j=384;j<402;j++)name+=" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890-"[p[j]&63];
  name=trim(name);
  out.push_back({name.empty()?"Program "+to_string(i/448+1):name,p});
 }
 return out;
}
static Data sound(int i,int wave=-1){
 Data p{};
 for(int t=0;t<2;t++){
  for(int j=0;j<2;j++){
   auto q=p.data()+192*t+64*j;
   q[0]=36+12*t+(j?(i%4==1?7:i%4==2?-12:0):0);
   q[1]=50+(j?1:-1)*(2+i%8);q[2]=11;q[3]=q[5]=1;q[6]=(i+j+t)%2;q[7]=max(0,wave);
   q[8]=15+i*2;q[9]=7;q[13]=68+(i*7)%33;q[14]=i%12;q[15]=11;q[17]=7;q[18]=25;
   int env[]={2,35,34,32,28,100,90,80,65};copy_n(env,9,q+22);
   q[35]=90;q[36]=50;q[38]=6;
   int amp[]={i>=8?30+i:2,30+i,40,45,24+2*i,100,95,85,i%4==3?15:78};
   copy_n(amp,9,q+39);
  }
  auto c=p.data()+192*t+128;c[10]=wave>=0?2:0;fill_n(c+17,5,50);c[23]=50;
  for(int k=25;k<37;k+=4)c[k+1]=c[k+3]=50;
  int fx[]={6,12,8,4,12,1,40,40,15+2*i,3,50};copy_n(fx,11,c+37);
 }
 int common[]={i>=8?1:0,24,0,0,24,24,50,50,2,12,0,0,i%8,20+i,90,50};
 copy_n(common,16,p.data()+402);return p;
}
struct Library {
 vector<Slot> slots;
 vector<Bank> banks;
 vector<int16_t> pcm;
 Library(){
  Dl_info info{};dladdr((void*)anchor,&info);
  string path=info.dli_fname?info.dli_fname:"";
  path=path.substr(0,path.rfind('/'))+"/../Resources/";
  Bytes a,b,rom;
  for(auto f:files(path+"ROMs")){
   auto x=readfile(path+"ROMs/"+f);
   if(x.size()==524288&&equal(x.begin(),x.begin()+262144,x.begin()+262144))x.resize(262144);
   if(x.size()==65536&&crc(x)==0xccba4e46)rom=x;
   if(x.size()==262144){if(crc(x)==0x1461c0fb)a=x;else if(crc(x)==0xe50599bf)b=x;}
   if(x.size()==524288&&crc(x)==0xe2aed2d9){a.assign(x.begin(),x.begin()+262144);b.assign(x.begin()+262144,x.end());}
  }
  const char* names[]={"Glass Orbit","Fifth Avenue","Low Tide","Silk Pluck","City Pulse","Seven Stars","Deep Blue","Ivory Dust","Night Air","Open Sky","Slow Motion","Solar Rain","Polar Light","Cloud Nine","Velvet Sea","Afterglow"};
  for(int i=0;i<16;i++){
   if(i%8==0)banks.push_back({i?"Atmospheres":"Circuit Keys",i});
   slots.push_back({names[i],sound(i)});
  }
  if(!a.empty()&&!b.empty()){
   a.insert(a.end(),b.begin(),b.end());
   for(int i=0;i<524288;i+=2){
    unsigned r=a[i]*256+a[i+1];
    unsigned o=(r&0x8000)|((r<<8)&0x4000)|((r>>1)&0x3f80)|((r<<1)&0x7e)|((r>>7)&1);
    pcm.push_back((o&32768?-1:1)*32767*exp2(((o&32767)-32767.0)/2048.0));
   }
   string labels(rom.begin(),rom.end());auto at=labels.find("Marmba");
   banks.push_back({"PCM Attacks",16});
   for(int i=0;i<47;i++)slots.push_back({at<labels.size()&&at+282<=labels.size()?trim(labels.substr(at+i*6,6)):"Wave "+to_string(i+1),sound(0,i)});
   for(auto f:files(path+"Banks")){
    auto dot=f.rfind('.');if(dot==string::npos)continue;
    auto ext=f.substr(dot);for(auto& c:ext)if(c>='A'&&c<='Z')c+=32;
    if(ext!=".mid"&&ext!=".syx"&&ext!=".midi")continue;
    auto s=decode(readfile(path+"Banks/"+f));
    if(s.empty()||banks.size()>=2050)continue;
    banks.push_back({trim(f.substr(0,dot)),int(slots.size())});slots.insert(slots.end(),s.begin(),s.end());
   }
  }
 }
};
static const Library& lib(){static Library l;return l;}
struct Voice{
 d5::Patch synth{};
 int v[56]{},program=0;
 bool reset=true,dirty=true,pedal=false,held[128]{};
 float gain=1,bend=0,mod=0,pressure=0,range=2;
 double step=32000./44100,pos=1;
 float a=0,b=0,c=0,d=0;
 void controls(){
  synth.set_mod_wheel(mod);synth.set_aftertouch(pressure);synth.set_bend_semis(bend*range);
 }
 void commit(){
  if(!dirty)return;
  auto p=lib().slots[program].data;
  auto add=[&](int idx,int id,int hi=100){p[idx]=clamp(p[idx]+v[id],0,hi);};
  if(v[4])p[402]=v[4]-1;
  add(417,5);add(415,6);add(403,12,60);
  if(v[13])p[414]=v[13]-1;
  for(int t=0;t<2;t++){
   int base=t*192,co=base+128;
   add(co+45,7);
   if(v[14+t]&&(!lib().pcm.empty()||v[14+t]<=2))p[co+10]=v[14+t]-1;
   if(v[48+t])p[co+46]=0;
   add(co+47,50+t);add(406+t,52+t,48);add(408+t,54+t);
   for(int j=0;j<2;j++){
    int q=base+64*j,k=16+16*t+8*j;
    add(q+35,k);add(q,k+1,72);add(q+13,k+2);add(q+14,k+3,30);
    add(q+39,k+4);add(q+40,k+5);add(q+47,k+6);add(q+43,k+7);
   }
  }
  auto spec=d5::patch_from_bytes(p.data(),lib().pcm.empty()?nullptr:lib().pcm.data());
  range=spec.bend_range;
  if(reset){synth.configure(spec,32000);fill_n(held,128,false);a=b=c=d=0;pos=1;}
  else synth.reconfigure(spec);
  controls();dirty=reset=false;
 }
};
extern "C" {
int df_banks(){return lib().banks.size();}
int df_count(){return lib().slots.size();}
int df_start(int b){return b>=0&&b<df_banks()?lib().banks[b].start:df_count();}
const char* df_name(int p){return p>=0&&p<df_count()?lib().slots[p].name.c_str():"";}
const char* df_bank_name(int b){return b>=0&&b<df_banks()?lib().banks[b].name.c_str():"";}
Voice* df_new(){lib();return new Voice;}
void df_drop(Voice* s){delete s;}
void df_newrate(Voice* s,double r){s->step=32000./clamp(r,8000.,384000.);s->reset=s->dirty=true;}
void df_choose(Voice* s,int p){s->program=clamp(p,0,df_count()-1);s->dirty=s->reset=true;}
void df_set(Voice* s,int id,int x){
 if(id==2)s->gain=powf(10,x/20.f);
 else if(id>=4&&id<56&&s->v[id]!=x){s->v[id]=x;s->dirty=true;}
}
void df_midi(Voice* s,const uint8_t* m){
 int op=m[0]&240,k=m[1]&127,x=m[2]&127;
 if(op==144&&x){s->commit();s->held[k]=false;s->synth.note_on(k,x/127.f);return;}
 if(op==128||op==144){if(s->pedal)s->held[k]=true;else s->synth.note_off(k);return;}
 if(op==176&&k==64){
  s->pedal=x>=64;
  if(!s->pedal)for(int i=0;i<128;i++)if(s->held[i]){s->synth.note_off(i);s->held[i]=false;}
 }
 if(op==176&&(k==120||k==123)){s->synth.silence();fill_n(s->held,128,false);}
 if(op==176&&k==1)s->mod=x/127.f;
 if(op==208||op==160)s->pressure=(op==208?k:x)/127.f;
 if(op==224)s->bend=(128*x+k-8192)/8192.f;
 if(!s->reset)s->controls();
}
void df_render(Voice* s,float* l,float* r,int n){
 s->commit();
 for(int i=0;i<n;i++){
  while(s->pos>=1){s->a=s->c;s->b=s->d;s->synth.next_stereo(s->c,s->d);s->pos-=1;}
  l[i]=s->gain*(s->a+s->pos*(s->c-s->a));r[i]=s->gain*(s->b+s->pos*(s->d-s->b));
  s->pos+=s->step;
 }
}
}

// Zig's glibc cross-link omits crtbeginS's .fini_array hook. Run only
// this DSO's registered C++ destructors before dlclose unmaps their code.
#if defined(__linux__) && defined(__GLIBC__)
extern "C" void* __dso_handle;
extern "C" void __cxa_finalize(void*);
__attribute__((destructor)) static void finalize_dfifty_module() {
    __cxa_finalize(&__dso_handle);
}
#endif
