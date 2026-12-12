import time, numpy as np, cv2
rng = np.random.default_rng(0)
src = cv2.GaussianBlur(rng.integers(0,255,(800,848),dtype=np.uint8),(5,5),0)
srcr = np.roll(src, 10, axis=1)
W, H = 320, 192
mx = np.tile(np.linspace(100, 748, W, dtype=np.float32), (H,1))
my = np.tile(np.linspace(200, 600, H, dtype=np.float32)[:,None], (1,W))
b = 5
s = cv2.StereoSGBM_create(minDisparity=0, numDisparities=64, blockSize=b, P1=8*b*b, P2=32*b*b, disp12MaxDiff=1, uniquenessRatio=25, speckleWindowSize=150, speckleRange=1, mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)
for rows in (192, 96):
    tr = ts = 0.0
    n = 30
    for _ in range(n):
        t0 = time.perf_counter()
        l = cv2.remap(src, mx[:rows], my[:rows], cv2.INTER_LINEAR)
        r = cv2.remap(srcr, mx[:rows], my[:rows], cv2.INTER_LINEAR)
        t1 = time.perf_counter()
        d = s.compute(l, r)
        t2 = time.perf_counter()
        tr += t1 - t0; ts += t2 - t1
    print("rows", rows, "remap ms %.1f" % (1000*tr/n), "sgbm ms %.1f" % (1000*ts/n), "max fps %.1f" % (n/(tr+ts)))
print("threads", cv2.getNumThreads())
