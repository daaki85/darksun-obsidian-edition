"""join_music.py SECONDS: the games' music, one track fading into the next, as long as the film."""
import subprocess, sys
P = '/tmp/film/piece/'; M = '/tmp/film/music/'; total = float(sys.argv[1])
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
# music: one track fades into the next
order = ['10', '14', '13', '18', '15', '22', '9']; have, use = 0, []
while have < total: n = order[len(use)%len(order)]; use.append(n); have += dur(M+n+'.wav')-4
args = []; f = ''
for i, n in enumerate(use): args += ['-i', M+n+'.wav']; f += f'[{i}:a]loudnorm=I=-27:TP=-4:LRA=7,aresample=48000[m{i}];'
last = 'm0'
for i in range(1, len(use)): f += f'[{last}][m{i}]acrossfade=d=4[x{i}];'; last = f'x{i}'
f += f'[{last}]atrim=0:{total:.2f},volume=8dB,alimiter=limit=0.8:level=false,afade=in:0:d=1.5,afade=out:st={total-4:.2f}:d=4[a]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',f,'-map','[a]','-c:a','aac','-b:a','48k',P+'music.m4a'],check=True)
