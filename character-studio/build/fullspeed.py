"""Windows puts background programs on the slow efficiency cores. This asks for normal speed, only for the given programs (or this one).
  python fullspeed.py PID PID ...      or   import fullspeed   at the top of a script"""
import ctypes,sys
from ctypes import wintypes as w
class S(ctypes.Structure): _fields_=[('Version',w.ULONG),('ControlMask',w.ULONG),('StateMask',w.ULONG)]
def on(pid=None):
    try:
        k=ctypes.WinDLL('kernel32',use_last_error=True); k.OpenProcess.restype=w.HANDLE; k.GetCurrentProcess.restype=w.HANDLE; k.SetProcessInformation.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD]
        h=k.OpenProcess(0x0200,False,pid) if pid else k.GetCurrentProcess(); s=S(1,1,0); return bool(h and k.SetProcessInformation(h,4,ctypes.byref(s),ctypes.sizeof(s)))
    except Exception: return False
if __name__=='__main__': print([(p,on(int(p))) for p in sys.argv[1:]])
else: on()
