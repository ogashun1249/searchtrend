# Xvfb 上の座標 (x, y) を XTest でクリックする（ブラウザUIのダイアログ操作用）
import ctypes, sys, time
x11 = ctypes.CDLL('libX11.so.6'); xt = ctypes.CDLL('libXtst.so.6')
x11.XOpenDisplay.restype = ctypes.c_void_p
d = ctypes.c_void_p(x11.XOpenDisplay(None))
x, y = int(sys.argv[1]), int(sys.argv[2])
xt.XTestFakeMotionEvent(d, -1, x, y, 0); x11.XFlush(d); time.sleep(0.2)
xt.XTestFakeButtonEvent(d, 1, True, 0); x11.XFlush(d); time.sleep(0.1)
xt.XTestFakeButtonEvent(d, 1, False, 0); x11.XFlush(d)
x11.XCloseDisplay(d)
