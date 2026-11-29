import sys, subprocess, numpy as np
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float)/32768
    n=len(x)//800
    fr = x[:n*800].reshape(n,800)
    rms = np.sqrt((fr**2).mean(1))
    db = 20*np.log10(rms+1e-6)
    # onset activity: positive changes of rms
    flux = np.clip(np.diff(rms),0,None).mean()*1000
    # first 10s, middle loudness
    print(f"{f:40s} len {len(x)/8000:6.1f}s  mean {db.mean():6.1f}dB  max {db.max():6.1f}  start10 {db[:100].mean():6.1f}  flux {flux:5.2f}")
