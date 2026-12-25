import sys,os,glob
H=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')+'/..'; G=H+'/game'
sys.dont_write_bytecode=True
[sys.path.insert(0,p) for p in (H,H+'/parts',G)]
import assemble as A
def figure(): return A.Figure()
