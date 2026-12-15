# usage: xinput.py key Escape | xinput.py click X Y   (XTest で OS レベルの入力を送る)
import ctypes, sys, time
x = ctypes.CDLL('libX11.so.6'); t = ctypes.CDLL('libXtst.so.6')
x.XOpenDisplay.restype = ctypes.c_void_p
x.XStringToKeysym.restype = ctypes.c_ulong
d = ctypes.c_void_p(x.XOpenDisplay(None))
if sys.argv[1] == 'key':
    kc = x.XKeysymToKeycode(d, x.XStringToKeysym(sys.argv[2].encode()))
    t.XTestFakeKeyEvent(d, kc, True, 0); t.XTestFakeKeyEvent(d, kc, False, 0)
else:
    t.XTestFakeMotionEvent(d, -1, int(sys.argv[2]), int(sys.argv[3]), 0); x.XFlush(d); time.sleep(0.2)
    t.XTestFakeButtonEvent(d, 1, True, 0); t.XTestFakeButtonEvent(d, 1, False, 0)
x.XFlush(d); x.XCloseDisplay(d)
