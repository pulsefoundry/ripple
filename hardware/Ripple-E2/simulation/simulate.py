"""Run with Python 3 and ngspice. Obtain OPA161x.LIB from TI SBOM396G first."""
import csv, json, math, re, subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
model=(p/'frontend.template').read_text()
lengths=json.loads((p/'lengths.json').read_text())
nodes={'sense':'Net-(D101-A)','noninv':'Net-(U1A-+)','fb':'Net-(U1A--)','fb2':'Net-(U1B--)','amp':'Net-(U1B-+)','amp2':'Net-(C114-Pad2)','isol':'Net-(C108-Pad1)','outac':'Net-(SW1-C)','scope':'Net-(J2-In)'}
freqs=[50,1000,100000,1000000]
def near(data,f):
 a=next(i for i,(x,y) in enumerate(data) if x>=f)
 if a==0 or data[a][0]==f:return data[a][1]
 x,y=data[a-1];u,v=data[a];return y+(v-y)*math.log(f/x)/math.log(u/x)
def run(name,mode,source,ctrl,*,vb=5,usb=0,cpmm=.15,coff=.35,cload=120,cref=47,cross=0,cfb=18):
 layout='\n'.join(f'Cpcb{i} {n} 0 {lengths[pad]*cpmm:.5f}p' for i,(n,pad) in enumerate(nodes.items(),1))
 sub=model.replace('LGVAL',f'{lengths["Net-(C101-Pad2)"]*0.55:.6f}n').replace('CGVAL',f'{lengths["Net-(C101-Pad2)"]*cpmm:.6f}p').replace('PIN',mode).replace('CFBVAL',f'{cfb}p').replace('LAYOUT',layout).replace('COFFVAL',f'{coff}p').replace('CLOADVAL',f'{cload}p').replace('EFFREF',f'{cref}u')
 top=['Ripple E2 post-layout estimate','.include OPA161x.LIB','.model d4148 D(Is=2.5n N=1.75 Cjo=4p)','Vdut src 0 '+source,'Rsrc src jin 0.1',f'Linput jin inp {lengths["/DUT"]*0.55:.6f}n',f'Cinput inp 0 {lengths["/DUT"]*cpmm:.6f}p',f'Vusb vbus 0 dc {vb} ac {usb}','Ron vbus feed 0.052','Xl inp feed out 0 path']
 # Optional capacitive pickup is independent of conducted feed-through.
 if cross:sub=sub.replace('.subckt path inp feed scope pick','.subckt path inp feed scope pick vraw').replace('Coff sense','Cusb vraw sense '+str(cross)+'p\nCoff sense');top[-1]='Xl inp feed out 0 vbus path'
 deck='\n'.join(top)+sub+'\n.control\n'+ctrl+'\nquit\n.endc\n.end\n'
 work=p/'runs';work.mkdir(exist_ok=True);(work/(name+'.cir')).write_text(deck)
 obj=subprocess.run(['ngspice','-b','runs/'+name+'.cir'],cwd=p,capture_output=True,text=True)
 (work/(name+'.log')).write_text(obj.stdout+obj.stderr)
 if obj.returncode or any(s in obj.stderr.lower() for s in ('error','failed','aborted')):raise RuntimeError(name+' '+obj.stderr)
 return obj.stdout
def ac(name,mode='outac',usb=0,**opts):
 run(name,mode,'dc 12 ac '+str(1-usb),'ac dec 80 1 100meg\nset wr_singlescale\nwrdata runs/'+name+'.dat mag(v(out))',usb=usb,**opts)
 return [tuple(map(float,r.split())) for r in (p/'runs'/(name+'.dat')).read_text().splitlines()]
def noise(mode,**opts):
 result=run('noise_'+mode,mode,'dc 12 ac 1','op\nprint v(xl.va) i(vusb)\nnoise v(out) Vdut dec 160 50 1meg\nprint inoise_total onoise_total',**opts)
 return {key:float(re.search(re.escape(key)+r' = ([-+.\deE]+)',result).group(1)) for key in ['v(xl.va)','i(vusb)','inoise_total','onoise_total']}
def tran(name,mode,f,amplitude):
 t=1/f
 result=run(name,mode,f'dc 12 sin(12 {amplitude:.12g} {f})',f'tran {t/300:.10g} {t*17:.10g}\nmeas tran vpp pp v(out) from={t*13:.10g} to={t*17:.10g}',vb=4.75)
 return float(re.search(r'^vpp\s*=\s*([\deE+.\-]+)',result,re.M).group(1))
def main():
 out={};curves={}
 for mode in ('outac','sense'):
  g=ac('gain_'+mode,mode);curves[mode]=g
  h=ac('usb_'+mode,mode,usb=1)
  out[mode]={'gains':[near(g,f) for f in freqs],'usb_uVrms':[near(h,f)/near(g,f)*1e5/math.sqrt(8) for f in freqs],'noise':noise(mode)}
 cases=[('light',.10,.15,80,47),('heavy',.22,1.0,160,23.5),('switch_2p',.22,2.0,160,23.5)]
 for tag,cp,co,cl,cr in cases:
  g=ac(tag,cpmm=cp,coff=co,cload=cl,cref=cr)
  curves[tag]=g;out[tag]={'gains':[near(g,f) for f in freqs],'peak_to_30MHz':max((v,f) for f,v in g if 50<=f<=3e7)}
 h=ac('usb_pickup',usb=1,cross=.02)
 out['usb_cross_0.02pF']=[near(h,f)/near(curves['outac'],f)*1e5/math.sqrt(8) for f in freqs]
 g0=ac('uncompensated_heavy',cpmm=.22,coff=1,cload=160,cref=23.5,cfb=1e-8)
 out['before_comp_heavy_peak']=max((v,f) for f,v in g0 if 50<=f<=3e7)
 out['pulse']={}
 for co in (.35,1,2):
  ctrl='tran 2n 7u\nmeas tran peak max v(out) from=1u to=4.9u\nmeas tran late avg v(out) from=4u to=4.9u\nmeas tran restpp pp v(out) from=6.5u to=6.98u'
  res=run('pulse_'+str(co),'outac','dc 12 pulse(12 12.0001 1u 5n 5n 4u 20u)',ctrl,coff=co,cpmm=.22 if co>=1 else .15,cload=160 if co>=1 else 120,cref=23.5 if co>=1 else 47)
  out['pulse'][str(co)]={k:float(re.search('^'+k+r'\s*=\s*([-+.\deE]+)',res,re.M).group(1)) for k in ('peak','late','restpp')}
 out['transient_Vpp']={name:tran(name,mode,f,amp) for name,mode,f,amp in [('ripple10','outac',1000,1e-5*math.sqrt(2)),('ripple100','outac',1000,1e-4*math.sqrt(2)),('amp_10mVpk','outac',1e6,.01),('bypass_100mVpk','sense',1e6,.1)]}
 with (p/'gain_sweep.csv').open('w',newline='') as dest:
  writer=csv.writer(dest);writer.writerow(['Hz',*curves])
  for i,(f,_) in enumerate(curves['outac']):writer.writerow([f,*[v[i][1] for v in curves.values()]])
 (p/'results.json').write_text(json.dumps(out,indent=2))
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
