from pathlib import Path as P
import re,json
rows=[];defaults=[]
def add(key,name,lo=0,hi=100,default=0,opts=None):
 if opts:hi=len(opts)-1
 rows.append((key,name,lo,hi,opts or []));defaults.append((default-lo)/(hi-lo))
add('bank','BANK',0,2049);add('preset','PRESET',0,99);add('master','LEVEL dB',-24,6,-4)
add('random','RANDOM',opts=['Off','Roll'])
add('mode','KEY MODE',opts=['Stored','Whole','Dual','Split'])
for k in ['Balance','Reverb','Chorus']:add(k.lower(),k.upper(),-50,50)
add('pitch','BEND',-8192,8191);add('mod','MOD',0,127);add('pressure','PRESSURE',0,127);add('pedal','DAMPER',opts=['Off','On'])
add('split','SPLIT',-24,24)
for k,n in [('REV TYPE',32),('U STRUCT',7),('L STRUCT',7)]:add(k.lower().replace(' ','_'),k,opts=['Stored']+list(map(str,range(1,n+1))))
for p in ['u1','u2','l1','l2']:
 for k,n in zip('Level Pitch Cutoff Reso Attack Decay Sustain Release'.split(),[100,24,50,15,50,50,50,50]):add(p+k.lower(),k.upper(),-n,n)
for k in ['Upper','Lower']:add(k.lower(),k.upper(),opts=['Stored','Mute'])
for k,n in [('Mix',50),('Shift',24),('Fine',50)]:
 for p in 'UL':add(p.lower()+k.lower(),p+' '+k.upper(),-n,n)
assert len(rows)==56
if __name__=='__main__':
 q=json.dumps
 P('src/bank.rs').write_text('const N:usize=56;static SPECS:[Spec;N]=[\n'+''.join('Spec{key:%s,name:%s,lo:%s.,hi:%s.,options:&%s},\n'%(q(k),q(n),l,h,q(o)) for k,n,l,h,o in rows)+'];\nconst DEFAULTS:[f64;N]='+str(defaults)+';\n')
