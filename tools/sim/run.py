import os, sys, struct, math, cmath, random
from sim import *
random.seed(4)
def antenna(f):
    if f<60e6: L=[(7.1e6,28,44),(14.17e6,32,62),(21.25e6,40,57),(28.5e6,42,70)]
    elif f<200e6: L=[(145.1e6,16,46),(158.4e6,13,60)]
    else: L=[(434e6,14,55)]
    y=sum(1/complex(r,r*q*(f/f0-f0/f)) for f0,q,r in L)
    z=1/(y+1/3000); return (z-50)/(z+50)*cmath.exp(-2j*math.pi*f*2e-9)
def lowpass(f):
    s=1j*f/30e6; h=1
    for k in range(1,6): h/=(s-cmath.exp(1j*math.pi*(2*k+4)/10))
    h*=0.96*cmath.exp(-2j*math.pi*f*6e-9); return h
state={'dut':'ant','len':5.0}
def true(f):
    d=state['dut']
    if d=='ant': return antenna(f),0
    if d=='open': return 1,0
    if d=='short': return -1,0
    if d=='load': return 0,0
    if d=='thru': return 0,1
    if d=='lpf': b=lowpass(f); return math.sqrt(max(0,1-min(1,abs(b)**2/.93)))*cmath.exp(-2j*math.pi*f*8e-9),b
    if d=='cable': return cmath.exp(-4j*math.pi*f*state['len']/(299792458*.66))*10**(-state['len']/5*(0.3+f/3e8)/20),0
def raw(f):
    """what an uncalibrated unit would see: directivity, tracking and source match errors, a bit of lead, leakage, noise"""
    a,b=true(f); n=lambda s:complex(random.gauss(0,s),random.gauss(0,s))
    ed=0.06*cmath.exp(-2j*math.pi*f*.3e-9); es=0.08*cmath.exp(1j-2j*math.pi*f*.4e-9); er=0.85*cmath.exp(-2j*math.pi*f*1.1e-9)
    return ed+er*a/(1-es*a)+n(3e-4), 0.7*cmath.exp(.5j-2j*math.pi*f*1.5e-9)*b+n(6e-5)
IDLE=6
def boot(elf=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../build/H.elf'), flash=None):
    s=Sim(elf,true,7); u=s.u
    if flash: u.mem_write(0x08018000,flash)
    s.stub('__core_init','__early_init','halInit','chSysInit','initPal','rtc_init','i2c_start','si5351_init','sduObjectInit','sduStart','sdStart','shell_update_speed',
      'usbStart','shell_reset_console','tlv320aic3204_init','initI2S','i2c_set_timings','si5351_set_frequency_offset','si5351_set_power','si5351_set_tcxo','adc_start_analog_watchdog',
      'adc_stop_analog_watchdog','touch_wait_release','si5351_set_band_mode','touch_prepare_sense','adc_init','si5351_bulk_write','touch_start_watchdog','HardFault_Handler')
    s.stub('adc_vbat_read',val=4020)
    def era():
        a,n=s.r(0),s.r(1); u.mem_write(a,b'\xff'*n); s.ret()
    def prog():
        d,src,n=s.r(0),s.r(1),s.r(2)&0xffff; u.mem_write(d,bytes(u.mem_read(src,n))); s.ret()
    s.hook('flash_erase_pages',era); s.hook('flash_program_half_word_buffer',prog)
    s.ch=0; s.freq=1e6; s.minsp=1<<40; s.sweeps=0
    def setf(): s.freq=s.r(0); s.ret(0)
    def sel(): s.ch=s.r(0)&1; s.ret()
    def gam():
        v=raw(s.freq)[s.ch]; u.mem_write(s.r(0),struct.pack('<ff',v.real,v.imag)); s.ret()
    s.hook('si5351_set_frequency',setf); s.hook('tlv320aic3204_select',sel); s.hook('calculate_gamma',gam)
    wc=s.sym['wait_count']; u.hook_add(UC_HOOK_MEM_READ,lambda *a:u.mem_write(wc,b'\0\0\0\0'),begin=wc,end=wc+1)
    # clock counter and jog
    s.now=1000; s.jog=[]
    def tim(u_,acc,a,sz,v,d): s.now+=300; u.mem_write(0x40000024,struct.pack('<I',s.now))
    u.hook_add(UC_HOOK_MEM_READ,tim,begin=0x40000024,end=0x40000027)
    def ida(u_,acc,a,sz,v,d): u.mem_write(0x48000010,struct.pack('<I',s.jog.pop(0) if s.jog else 0))
    u.hook_add(UC_HOOK_MEM_READ,ida,begin=0x48000010,end=0x48000013)
    s.loops=0; s.idle=0; s.want=0; s.stopped=False
    def slp():
        s.now+=2000; s.ret(); s.idle+=1
        if s.idle>=IDLE and s.want: s.stopped=True; s.at='wait'; u.emu_stop()
    s.hook('chThdSleep',slp)
    def tcheck():
        s.ret(2 if s.touch and s.touch[2]>0 else 3)
        if s.touch: s.touch=(s.touch[0],s.touch[1],s.touch[2]-1)
    def tpos():
        u.mem_write(s.r(0),struct.pack('<i',s.touch[0])); u.mem_write(s.r(1),struct.pack('<i',s.touch[1])); s.ret()
    s.hook('touch_check',tcheck); s.hook('touch_position',tpos)
    s.booted=False
    def mk(): s.booted=True; u.emu_stop()
    s.hook('chThdCreateStatic',mk)
    def uip():
        s.idle=0; s.loops+=1
        if s.want and s.loops>=s.want: s.stopped=True; s.at='loop'; u.emu_stop()
    s.hook('ui_process',uip)
    u.reg_write(UC_ARM_REG_MSP,0x20000400); s.run(s.sym['Reset_Handler']); assert s.booted,('stuck',s.where())
    s.STK=0x20012000; u.mem_map(0x20010000,0x2000); u.mem_write(0x20010000,b'\xa5'*0x2000); u.reg_write(UC_ARM_REG_SP,s.STK)
    s.pc=s.sym['Thread1']
    return s
def loops(s,n=3):
    """run n more main loops, or until the firmware sits waiting for the user in a full-screen page"""
    s.want=s.loops+n+1; s.idle=0; s.stopped=False
    s.run(s.pc,3_000_000_000); assert s.stopped,('stuck',s.where()); s.want=0; s.pc=s.u.reg_read(UC_ARM_REG_PC)
def tap(s,x,y,n=3):
    s.touch=(x,y,1); s.u.mem_write(s.sym['operation_requested'],b'\x02'); loops(s,n); s.touch=None
def jog(s,bits,n=3):  # 2 = one way, 8 = other way, 4 = press
    s.jog=[bits]; s.u.mem_write(s.sym['operation_requested'],b'\x01'); loops(s,n); s.jog=[]
def count(s):
    u=s.u; m,=struct.unpack('<I',u.mem_read(s.sym['menu_stack']+4*u.mem_read(s.sym['menu_current_level'],1)[0],4)); n=0
    while m:
        n+=1; m+=10
        if u.mem_read(m,1)[0]==0: m,=struct.unpack('<I',u.mem_read(m+6,4))
    return n
def btn(s,k,n=3): tap(s,285,int((k+.5)*(225//max(8,count(s))))+1,n)
def is_menu(s): return s.u.mem_read(s.sym['ui_mode'],1)[0]==1
def menu(s):
    if not is_menu(s): tap(s,150,90)
def close(s):
    if is_menu(s): tap(s,150,90)
def stack(s):
    m=bytes(s.u.mem_read(s.STK-0x2000,0x2000)); return 0x2000-next(i for i,b in enumerate(m) if b!=0xa5)
def prop(s):
    cp=s.sym['current_props']; f0,f1,c0,c1=struct.unpack('<IIII',s.u.mem_read(cp+4,16)); st,=struct.unpack('<H',s.u.mem_read(cp+36,2)); return f0,f1,c0,c1,hex(st)
def meas(s,ch=0):
    d=struct.unpack('<202f',s.u.mem_read(s.sym['measured']+808*ch,808)); return [complex(d[2*i],d[2*i+1]) for i in range(101)]
def err(s,ch=0):
    """largest error of the on-screen data against the true device"""
    f0,f1=prop(s)[:2]; return max(abs(m-true(f0+(f1-f0)*i/100)[ch]) for i,m in enumerate(meas(s,ch)))
