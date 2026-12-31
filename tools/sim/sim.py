"""Runs the real NanoVNA-H firmware ELF in an ARM emulator and captures the LCD.
Only hardware is faked: clock/I2C/codec start-up, the RF sweep (synthetic antenna,
cable and filter), battery, touch input and flash writes."""
import struct, math, cmath, random, sys
from unicorn import *
from unicorn.arm_const import *
from elftools.elf.elffile import ELFFile
from PIL import Image
RET=0x1FFF0000
class Sim:
    def __init__(s, elf, dut, dcpin):
        s.dut=dut; s.dcpin=dcpin; s.touch=None; s.trace=False
        e=ELFFile(open(elf,'rb')); s.sym={}
        for y in e.get_section_by_name('.symtab').iter_symbols():
            if y.name and y['st_info']['type'] in('STT_FUNC','STT_OBJECT','STT_NOTYPE'): s.sym.setdefault(y.name,y['st_value'])
        u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M0)
        u.mem_map(0,0x20000); u.mem_map(0x08000000,0x20000); u.mem_map(0x20000000,0x4000)
        u.mem_map(0x40000000,0x100000); u.mem_map(0x48000000,0x2000); u.mem_map(0xE0000000,0x100000); u.mem_map(0x1FFF0000,0x10000)
        u.mem_write(0x08000000,b'\xff'*0x20000)
        for g in e.iter_segments():
            if g['p_type']=='PT_LOAD' and g['p_filesz']: u.mem_write(g['p_paddr'],g.data())
        u.mem_write(0,bytes(u.mem_read(0x08000000,0x20000)))
        s.fb=[[0]*320 for _ in range(240)]; s.win=[0,319,0,239]; s.cx=s.cy=0; s.hi=None; s.cmd=0; s.args=[]; s.dc=1; s.rxne=0
        s.hooks={}; s.tick=0
        u.hook_add(UC_HOOK_MEM_WRITE,s.wr,begin=0x40000000,end=0x480017FF)
        u.hook_add(UC_HOOK_MEM_READ,s.rd,begin=0x40000000,end=0x480017FF)
        u.hook_add(UC_HOOK_MEM_INVALID,s.bad)
    def bad(s,u,acc,a,sz,v,d): print('BAD ACCESS',hex(a),'pc',hex(u.reg_read(UC_ARM_REG_PC)),s.where()); return False
    def where(s,pc=None):
        pc=pc or s.u.reg_read(UC_ARM_REG_PC); b=max(((v&~1,k) for k,v in s.sym.items() if 0x08000000<=(v&~1)<=pc),default=(0,'?')); return b[1]
    def byte(s,b):
        if not s.dc: s.cmd=b; s.args=[]; s.hi=None; return
        if s.cmd in(0x2A,0x2B):
            s.args.append(b)
            if len(s.args)==4:
                a,z=struct.unpack('>HH',bytes(s.args)); i=0 if s.cmd==0x2A else 2; s.win[i:i+2]=[a,z]; s.cx,s.cy=s.win[0],s.win[2]
        elif s.cmd==0x2C:
            if s.hi is None: s.hi=b; return
            p=(s.hi<<8)|b; s.hi=None
            if s.cy<240 and s.cx<320: s.fb[s.cy][s.cx]=p
            s.cx+=1
            if s.cx>s.win[1]: s.cx=s.win[0]; s.cy+=1
    def wr(s,u,acc,a,sz,v,d):
        if a==0x4001300C:
            s.rxne=1
            for i in range(sz): s.byte((v>>(8*i))&255)
        elif a==0x48000418:
            if v>>s.dcpin&1: s.dc=1
            elif v>>(16+s.dcpin)&1: s.dc=0
        elif a==0x48000428:
            if v>>s.dcpin&1: s.dc=0
        elif a==0x48000414: s.dc=v>>s.dcpin&1
        elif a in(0x40020030,0x4002001C) and v&1:
            n,=struct.unpack('<I',u.mem_read(a+4,4)); m,=struct.unpack('<I',u.mem_read(a+12,4)); w=1<<((v>>10)&3)
            if v&0x10 and n:
                data=bytes(u.mem_read(m,n*w)) if v&0x80 else bytes(u.mem_read(m,w))*n
                for b in data: s.byte(b)
            u.mem_write(a+4,b'\0\0\0\0')
    def rd(s,u,acc,a,sz,v,d):
        if a==0x40013008: u.mem_write(a,struct.pack('<H',2|s.rxne))
        elif a==0x4001300C: s.rxne=0; u.mem_write(a,b'\0\0')
    def r(s,n): return s.u.reg_read(UC_ARM_REG_R0+n)
    def ret(s,v=0): s.u.reg_write(UC_ARM_REG_R0,v&0xffffffff); s.u.reg_write(UC_ARM_REG_PC,s.u.reg_read(UC_ARM_REG_LR)|1)
    def hook(s,name,fn):
        if name not in s.sym: print('no symbol',name); return
        a=s.sym[name]&~1; s.u.hook_add(UC_HOOK_CODE,lambda u,ad,sz,d:fn(),begin=a,end=a)
    def stub(s,*names,val=0):
        for n in names: s.hook(n,lambda v=val:s.ret(v))
    def run(s,addr,limit=400_000_000,**k): s.u.emu_start(addr|1,RET,count=limit)
    def png(s,path,scale=2):
        im=Image.new('RGB',(320,240)); px=im.load()
        for y in range(240):
            for x in range(320):
                p=s.fb[y][x]; px[x,y]=((p>>11)*255//31,((p>>5)&63)*255//63,(p&31)*255//31)
        im.resize((320*scale,240*scale),Image.NEAREST).save(path)
