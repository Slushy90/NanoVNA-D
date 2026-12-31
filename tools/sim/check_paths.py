exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'check_charts.py')).read().split("# guided cal")[0].replace("btn(s,6); shot('03'","pass #"))
st=lambda:int(prop(s)[4],16)
btn(s,6); wiz(['open','short','load']); state['dut']='ant'; loops(s,3); ok('HF saved+applied',st()&0x100 and err(s)<.01,hex(st()))
scale=lambda:round(struct.unpack('<f',s.u.mem_read(s.sym['current_props']+SC,4))[0],3)
raw_=bytes(s.u.mem_read(s.sym['current_props']+38,24)); SC=38+next(i for i in range(0,20,2) if abs(struct.unpack('<f',raw_[i:i+4])[0]-.5)<1e-6)
menu(s); btn(s,0); ok('scale changed',scale()==1.0,scale()); btn(s,1); btn(s,3); loops(s,3); shot('a1','Band changed: scale kept'); ok('scale kept',scale()==1.0,scale())
ok('marine range, HF cal switched off',prop(s)[0]==156000000 and not st()&0x100,prop(s))
menu(s); btn(s,1); btn(s,0); loops(s,3); ok('HF again: cal on',st()&0x100 and err(s)<.01)
menu(s); btn(s,4); f1=prop(s); btn(s,5); loops(s,2); f=prop(s); ok('zoom in then out stays in the band',f1[1]-f1[0]<8e6 and f[0]>=1500000 and f[1]<=31000000,f1[:2],f[:2])
btn(s,5); btn(s,5) if prop(s)[:2]!=(1500000,31000000) else None; f=prop(s); ok('stops at the full band',f[:2]==(1500000,31000000) and st()&0x100,f[:2])
btn(s,5); loops(s,2); ok('then wider, cal off',prop(s)[1]>31000000 and not st()&0x100,prop(s)[:2]); shot('a2','Zoomed out past the band')
btn(s,7); btn(s,2); btn(s,0); state['dut']='lpf'; loops(s,3); ok('thru view, HF',prop(s)[:2]==(1500000,31000000)); shot('a3','Through, port 2 not calibrated')
# calibrate HF including THRU from the through chart: must come back to the through chart
menu(s); btn(s,5); ok('wizard',s.at=='wait'); wiz(['open','short','load'],True); state['dut']='lpf'; loops(s,3); shot('a4','Calibrated from THROUGH, back on THROUGH'); ok('S21 cal',st()&0x180==0x180 and err(s,1)<.01,round(err(s,1),4)); ok('stack',stack(s)<900,stack(s))
# range check on a full power cycle from this state
fl=bytes(s.u.mem_read(0x08018000,0x8000)); s=boot(flash=fl); state['dut']='ant'; loops(s,3); shot('a5','Next power-up'); ok('starts on SWR',scale()==.5 and err(s)<.01)
# every band calibrates into its own slot
for k in range(1,4): menu(s); btn(s,1); btn(s,k); menu(s); btn(s,6); wiz(['open','short','load']); state['dut']='ant'
good=[]
for k in (0,1,2,3): menu(s); btn(s,1); btn(s,k); loops(s,2); good.append(round(err(s),4))
ok('all four bands',max(good)<.01,good)
menu(s); btn(s,7); btn(s,5); shot('ab','Calibrate list'); close(s)
s=boot(); loops(s,2); menu(s); btn(s,7); btn(s,7); btn(s,0); s.png('d1.png'); btn(s,1); btn(s,0); loops(s,2); tap(s,150,90); s.png('d2.png'); menu(s); s.png('d3.png')
s=boot(); loops(s,2); menu(s); btn(s,7); btn(s,5); btn(s,5); s.png('d4.png'); btn(s,2); s.png('d5.png'); 
s=boot(); loops(s,2); state.update(dut='cable',len=5.0); menu(s); btn(s,7); btn(s,3); btn(s,1); loops(s,3); shot('a6','Cable: 5 m'); menu(s); shot('a7','Cable quick menu'); btn(s,3); s.png('d6.png'); 
for x,y in((120,78),(280,185)): tap(s,x,y)
loops(s,3); shot('a8','Typed the known length: gives VF')
state['len']=8.0; menu(s); btn(s,1); btn(s,1); loops(s,3); shot('ac','Next cable, 8 m: measured again'); L,=struct.unpack('<f',s.u.mem_read(s.sym['real_cable_len'],4)); ok('typed length forgotten',L==0)
s=boot(); state['dut']='ant'; loops(s,2); menu(s); btn(s,2); loops(s,2); tap(s,150,90) if False else btn(s,7); shot('a9','Smith chart'); 
import subprocess
from sheet import sheet
sheet([p for p in P if p[0][0]=='a']+[(f'd{i}',f'd{i}') for i in range(1,7)],'r3.png',3,.8)
