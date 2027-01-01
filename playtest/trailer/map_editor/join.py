"""join.py OUT.mp4 KBPS PIECE...: pieces one after the other, the games' music under them, two passes."""
import subprocess, sys, os
P = '/tmp/film/piece/'; M = '/tmp/film/music/'
out, kbps, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
open(P+'list.txt','w').write('\n'.join(f'file {P}{n}.mp4' for n in names)); total = sum(dur(f'{P}{n}.mp4') for n in names)
# music: one track fades into the next
order = ['10', '14', '13', '18', '15', '22', '9']; have, use = 0, []
while have < total: n = order[len(use)%len(order)]; use.append(n); have += dur(M+n+'.wav')-4
args = []; f = ''
for i, n in enumerate(use): args += ['-i', M+n+'.wav']; f += f'[{i}:a]loudnorm=I=-27:TP=-4:LRA=7,aresample=48000[m{i}];'
last = 'm0'
for i in range(1, len(use)): f += f'[{last}][m{i}]acrossfade=d=4[x{i}];'; last = f'x{i}'
f += f'[{last}]atrim=0:{total:.2f},volume=8dB,alimiter=limit=0.8:level=false,afade=in:0:d=1.5,afade=out:st={total-4:.2f}:d=4[a]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',f,'-map','[a]','-c:a','aac','-b:a','56k',P+'music.m4a'],check=True)
V = ['-f','concat','-safe','0','-i',P+'list.txt']; X = ['-c:v','libx264','-preset','medium','-b:v',f'{kbps}k','-maxrate',f'{kbps*6}k','-bufsize',f'{kbps*12}k','-g','600','-bf','8','-tune','animation','-pix_fmt','yuv420p','-passlogfile',P+'pass'+os.path.basename(out)]
subprocess.run(['ffmpeg','-v','error','-y',*V,*X,'-pass','1','-an','-f','null','-'],check=True)
subprocess.run(['ffmpeg','-v','error','-y',*V,'-i',P+'music.m4a',*X,'-pass','2','-c:a','copy','-map','0:v','-map','1:a','-movflags','+faststart',out],check=True)
print(out, round(total,1), 's', os.path.getsize(out)/1e6, 'MB', use)
