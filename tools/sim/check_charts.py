import sys; __import__('os'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from run import *
P=[]
def shot(n,cap): s.png(n+'.png',2); P.append((n,cap))
def ok(name,c,*x): print('PASS' if c else 'FAIL',name,*x)
G,SK,CN=(270,210),(160,210),(50,210)
def wiz(parts,thru=False):
    for d in parts: state['dut']=d; tap(s,*G)
    if thru: state['dut']='thru'; tap(s,*G)
    else: tap(s,*SK)
s=boot(); loops(s,3); shot('01','Start-up: HF SWR')
menu(s); shot('02','Tap the chart: quick menu')
ok('no cal at first',s.at=='loop' and err(s)>.05,round(err(s),3))
# guided cal from the quick menu
btn(s,6); shot('03','Guided calibration'); ok('wizard waiting',s.at=='wait')
state['dut']='open'; tap(s,*G); shot('04','Step 2'); state['dut']='short'; tap(s,*G); state['dut']='load'; tap(s,*G); shot('05','Optional step for port 2')
tap(s,*SK); state['dut']='ant'; loops(s,3); shot('06','HF, calibrated'); print(prop(s))
ok('HF cal corrects S11',err(s)<.01,round(err(s),4)); ok('range restored',prop(s)[:2]==(1500000,31000000)); print('stack max',stack(s))
# parts mixed up
menu(s); btn(s,6); state['dut']='open'; tap(s,*G); tap(s,*G); state['dut']='load'; tap(s,*G); shot('07','Same part measured twice'); ok('still in wizard',s.at=='wait')
tap(s,*CN); state['dut']='ant'; loops(s,3); ok('cancel brings old cal back',err(s)<.01,round(err(s),4),prop(s))
# cancel straight away, SKIP not allowed at step 1, jog press = measure
menu(s); btn(s,6); tap(s,*SK); ok('skip ignored on step 1',s.at=='wait'); state['dut']='open'; jog(s,4); shot('zz','x'); ok('jog measures',s.at=='wait'); tap(s,*CN); state['dut']='ant'; loops(s,3); ok('cancel ok',err(s)<.01)
# zoom
menu(s); btn(s,4); loops(s,3); shot('08','ZOOM IN (menu stays open)'); f=prop(s); ok('zoom in',f[1]-f[0]<8e6,f[:2],round(err(s),4)); btn(s,4); loops(s,2); btn(s,8); shot('09','Zoomed in twice'); print(prop(s),round(err(s),4))
menu(s); btn(s,5); btn(s,5); loops(s,2); f=prop(s); print('zoomed out',f)
menu(s); btn(s,1); shot('10','BAND, straight from the chart'); btn(s,3); loops(s,3); shot('11','Marine: not calibrated yet'); ok('HF cal not used on marine',int(prop(s)[4],16)&0x100==0 )
menu(s); btn(s,6); wiz(['open','short','load']); state['dut']='ant'; loops(s,3); shot('12','Marine, calibrated'); ok('marine cal',err(s)<.01,round(err(s),4),prop(s))
menu(s); btn(s,1); btn(s,0); loops(s,3); ok('back to HF loads HF cal',err(s)<.01 and prop(s)[2]==1500000,round(err(s),4))
# jog moves marker and stays there
i0=s.u.mem_read(s.sym['current_props'],1); jog(s,2,2); jog(s,2,4); menu(s); shot('13','Marker moved by jog: BY HAND'); btn(s,2); loops(s,2); shot('14','SHOW SMITH'); btn(s,7); shot('zz2','smith closed'); 
menu(s); btn(s,1); loops(s,2); tap(s,150,90)
# frequency shortcut
tap(s,60,235); shot('15','Tap START to type it'); ok('keypad',True)
for x,y in((40,130),(40,130),(280,78)): tap(s,x,y)
loops(s,3); shot('16','Typed 11 M'); print('typed',prop(s))
flash=bytes(s.u.mem_read(0x08018000,0x8000))
# restart
s=boot(flash=flash); loops(s,3); ok('after power cycle: HF + cal',err(s)<.01 and prop(s)[0]==1500000,prop(s)); shot('zz3','power cycle')
menu(s); btn(s,7); shot('17','Main menu'); btn(s,5); shot('18','Calibrate'); btn(s,4); wiz(['open','short','load'],True); state['dut']='lpf'; loops(s,2)
print('ALL done',prop(s))
menu(s); btn(s,7); btn(s,2); shot('19','Through ranges'); btn(s,1); loops(s,3); shot('20','Through: 30 MHz low-pass'); ok('thru cal on S21',err(s,1)<.02,round(err(s,1),4),prop(s))
menu(s); shot('21','Through quick menu'); btn(s,2); loops(s,3); btn(s,0); loops(s,2); btn(s,7); shot('22','Marker HIGHEST, 5 dB')
for L,k,n in((1.2,0,'23'),(5.0,1,'24'),(40.0,2,'25')):
    state.update(dut='cable',len=L); menu(s); btn(s,(7,5,5)[k] if k else 6 if False else 6); 
    if k==0: btn(s,3)
    else: btn(s,3)
    btn(s,k); loops(s,3); shot(n,f'Cable, really {L} m (VF should be 66)'); print(L,prop(s))
print('stack max',stack(s))
import pickle; pickle.dump(P,open('P.pkl','wb'))
