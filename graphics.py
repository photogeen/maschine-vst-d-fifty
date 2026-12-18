from pathlib import Path
from params import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,radians
import random,subprocess
from functools import lru_cache
S=3
D=Path('panel/DFifty');D.mkdir(exist_ok=True,parents=True)
screens=Path('screens');screens.mkdir(exist_ok=True)
ink='#312341'
silver='#c5c6c8'
def xy(*v):return tuple(round(i*S) for i in v)
def rect(d,x,y,w,h,c,r=0):d.rounded_rectangle(xy(x,y,x+w,y+h),round(S*r),fill=c)
def line(d,x,y,u,v,c,w=1):d.line(xy(x,y,u,v),fill=c,width=round(S*w))
def disk(d,x,y,r,c):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c)
def grey(n):return (n,n,n+2)
@lru_cache(None)
def font(n):return ImageFont.truetype('artwork/BarlowCondensed-Bold.ttf',int(n*S))
def text(d,x,y,t,n=15,c=ink,w=110,anchor='mm'):
 while font(n).getlength(t)>w*S:n-=.25
 d.text(xy(x,y),t,font=font(n),anchor=anchor,fill=c)
black='#09090b';cream='#e6e5e3';accent='#75e0ca';dark='#112f30'
def grad(d,x,y,w,h,top,bottom,r=0):
 rect(d,x,y,w,h,bottom,r)
 for i in range(int(h)):
  c=tuple(round(a+(b-a)*i/max(1,h-1)) for a,b in zip(top,bottom))
  z=max(0,r-min(i,h-i-1))*.46
  line(d,x+z,y+i+.4,x+w-z,y+i+.4,c,1.1)

def led(d,x,y,on,r=3):
 disk(d,x,y,r+1.6,'#060608')
 if on:
  for a,c in [(1.22,'#972c1c'),(1,'#ff4534'),(.65,'#ff7552')]:disk(d,x,y,r*a,c)
  disk(d,x-.6,y-.7,.38*r,'#fff3bb')
 else:
  disk(d,x,y,r,'#522526');disk(d,x-.5,y-.8,r*.4,'#81443d')

def key(d,x,y,w,h,label='',active=False,style='black',size=14):
 top,low,fg={'black':((73,75,81),(31,32,37),'#f4f3ea'),'grey':((132,137,148),(70,74,85),'#fff'),'gold':((251,216,119),(181,134,48),'#302411'),'blue':((119,179,218),(59,107,148),'#081c2c'),'red':((215,103,87),(142,43,32),'#fff7dd')}[style]
 rect(d,x-w/2-2,y-h/2-2,w+4,h+7,'#525357',3)
 rect(d,x-w/2-2,y-h/2-3,w+4,h+7,'#08090c',3)
 rect(d,x-w/2,y-h/2+2,w,h,'#17171a',2)
 y+=1 if active else -1
 grad(d,x-w/2,y-h/2,w,h,top,low,3)
 line(d,x-w/2+2,y-h/2,x+w/2-2,y-h/2,'#bfc4c6' if style!='gold' else '#fff4bd',.8)
 if label:text(d,x,y-.5,label,size,fg,w-5)
def rubber(d,x,y,w,h):
 rect(d,x-w/2-2,y-h/2-1,w+4,h+6,'#050506',3)
 grad(d,x-w/2,y-h/2,w,h,(92,93,97),(23,24,27),2)
 line(d,x-w/2+1,y-h/2,x+w/2-1,y-h/2,'#b7babc',.8)
def tri(d,x,y,dx,dy):
 d.polygon([xy(x+dx,y+dy),xy(x-dx-dy,y-dy+dx),xy(x-dx+dy,y-dy-dx)],fill='#ebece9')
def lcd(d,x,y,w,h):
 rect(d,x-5,y-5,w+10,h+11,'#626267',4)
 rect(d,x-5,y-6,w+10,h+11,'#070709',4)
 grad(d,x,y,w,h,*glass)
 for i in range(3):line(d,x,y+i,x+w,y+i,shadow[i],1)
def paint():
 im=Image.new('RGB',xy(480,237),black);d=ImageDraw.Draw(im)
 grad(d,0,0,480,237,*body)
 line(d,0,1,480,1,'#63646a',.6)
 for x in (9,471):
  disk(d,x,15,3.8,'#0c0d0f');disk(d,x,15,2.8,'#4b4d51');line(d,x-1.6,16.3,x+1.6,13.7,'#16171a',1)
 return im,d
body=((49,53,58),(23,27,34))
glass=((98,185,173),(151,228,198))
shadow=['#26554e','#447d74','#519187']
dark='#122e32';accent='#a1ead5';cream='#eff4f5'
titles=['PATCH','CONTROL','UPPER 1','UPPER 2','LOWER 1','LOWER 2','TONE']
values=['Factory','Fantasia','-4 dB','Off','Stored','+0','+0','+0']
def kind(j):
 if j==0:return 'bank'
 if j==1:return 'program'
 if j in (5,8,50,51):return 'stick'
 if j in (4,13,14,15):return 'select'
 if len(rows[j][4])==2:return 'toggle'
 return 'dial'
def control(d,t,k):
 if t=='stick':
  for r,c in [(47,'#646870'),(46,'#090b0d'),(42,'#42464a'),(40,'#191b20'),(36,'#111419')]:disk(d,55,61,r,c)
  for i in range(4):
   a=radians(i*90);line(d,55+38*cos(a),61+38*sin(a),55+44*cos(a),61+44*sin(a),'#e7e8e9',1.4)
  for i in range(5):disk(d,55,61,28-i*4,grey(29+i*6));disk(d,55,61,26-i*4,grey(14+i*4))
  x=55+54*(k/63-.5)
  line(d,55,61,x,45,'#0c0c0d',11);line(d,53,60,x-2,45,'#aaaeb6',3)
  disk(d,x+2,46,16,'#090a0d')
  for i in range(15):disk(d,x-i*.31,44-i*.4,15-i,grey(int(26+105*(i/15)**2)))
  disk(d,x-5,37,2,'#dcdde4')
  text(d,55,115,'−     +',13,cream)
 elif t in ('bank','select'):
  for i in range(8):
   rect(d,9+12*i,17,8,8,'#101218',1)
   rect(d,10+12*i,18,6,6,'#ff6034' if i==round(k/9) else '#682e28',1)
  for y,label in [(48,'INC  +'),(86,'DEC  −')]:
   key(d,55,y,77,26,label,False,'gold' if t=='bank' else 'grey')
 elif t=='program':
  for row in range(2):
   text(d,55,10+56*row,['BANK','NUMBER'][row],12,'#90c9f3')
   n=[k//8,k%8][row]
   for i in range(8):
    x=9+i*13;y=27+56*row
    led(d,x,y,i==n,2.7)
    rect(d,x-5,y+7,10,16,'#797e87' if i==n else '#434952',1)
    text(d,x,y+14,str(i+1),11,cream)
 elif t=='toggle':
  led(d,55,27,k>31,4)
  key(d,55,60,75,33,'',k>31,'blue')
  rect(d,31,57,48,3,'#223645',1)
  text(d,55,97,'ON / OFF',12,cream)
 else:
  rect(d,41,7,28,107,'#5b6468',2);rect(d,41,6,28,107,'#090a0c',2)
  rect(d,44,9,22,101,'#272c33');rect(d,51,10,8,99,'#040506')
  for i in range(11):
   y=17+8.5*i;line(d,73,y,80 if i%5 else 87,y,'#d5e0e9')
  y=102-85*k/63;rubber(d,55,y,41,22)
  for dy in (-6,6):line(d,38,y+dy,72,y+dy,'#161919',1.6)
  rect(d,35,y-1,40,2,'#ecf0ee')
def logo(d):
 text(d,21,17,'D-FIFTY',25,'#80c5ff',92,'lm')
 rect(d,21,32,85,2,'#438bc8')
def page(d,pg,side):
 text(d,240,18,titles[pg],18,cream)
 for j in range(7):
  x=331+19*j
  rect(d,x,12,14,10,'#121518',1);rect(d,x+2,14,10,6,'#ff5532' if pg==j else '#622a28')
 for i in range(4):
  x=60+i*120
  rect(d,x-54,44,108,22,'#345e85',2)
  text(d,x,54,rows[pg*8+side*4+i][1],15,cream,102)
 lcd(d,11,200,458,27)
 for x in (120,240,360):line(d,x,203,x,224,'#579789')
valueY=201
controlY=73
knobs=[kind(j) for j in range(len(rows))]
strips={}
for t in sorted(set(knobs)):
 strip=Image.new('RGBA',(110,124*64))
 for k in range(64):
  im=Image.new('RGBA',xy(110,124));control(ImageDraw.Draw(im),t,k)
  strip.paste(im.resize((110,124),Image.Resampling.LANCZOS),(0,k*124))
 strips[t]=strip;strip.save(D/(t+'.png'))
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint();logo(d);page(d,pg,side)
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'dfiftyp{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;k=round(defaults[j]*63)
    a=strips[knobs[j]].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,controlY),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,values[j],16,dark,96)
    v=t.resize((100,26));img.paste(v,(10+i*120,valueY),v)
   preview.paste(img,(480*side,0))
 if pg==0:preview.save(screens/'preview-1.png')
im,d=paint();logo(d);lcd(d,12,46,456,180);rect(d,14,123,452,26,dark,2)
im.resize((480,237)).save(D/'picker.png')
for view,items,pos in [('bank',['Factory'],0),('preset',['Fantasia','Metal Harp','Jazz Guitar Duo','Arco Strings','Horn Section','Living Calliope','D-50 Voices'],3)]:
 ui=im.copy();d=ImageDraw.Draw(ui)
 text(d,307,20,('BANK' if view=='bank' else 'Factory')+f'    /    {pos+1} OF {1 if view=="bank" else 64}',17,cream,327)
 for i,label in enumerate(items[:pos+4]):text(d,240,136+26*(i-pos),f'{i+(view=="bank"):02}   {label}',19 if i==pos else 17,accent if i==pos else dark,430)
 ui.resize((480,237)).save(screens/f'{view}-list.png')

wide=D/'MST_wide_v3.png'
def mag(*args):subprocess.run(['magick',*args],check=True)
mag('artwork/D-FIFTY.png','-resize','366x116','-gravity','center','-background','#282828','-extent','480x172','-alpha','remove','-alpha','off','-strip',wide)
mag(wide,'-resize','240x','-background','#282828','-gravity','center','-extent','240x196','-strip',D/'MST_logo.png')
for keyname,dims in [('plugin','127x70'),('artwork','134x66')]:
 mag(screens/'preview-1.png','-crop','480x237+0+0','+repage','-resize',dims,'-gravity','center','-background','#202124','-extent',dims,'-strip',D/('MST_'+keyname+'_v2.png'))
mag(D/'MST_plugin_v2.png','-gravity','center','-background','#161719','-extent','151x172',wide,'+append',screens/'overview.png')
