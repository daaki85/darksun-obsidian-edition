"""scenes.py open|blankwalk|play|end: the film's shots from the game itself (1920x1080, the caption on a dark band clear of the game's boxes)."""
import subprocess, sys
from PIL import Image, ImageDraw
from compose import *
GAME = '/tmp/trailer/raw/'; FIGHT = (1440, 810, 0, 222)  # the fight drawn nearer: 4 screen pixels for each of the game's in place of 3
LOW, MID = 985, 690
def band(text, y, path):
    im = Image.new('RGBA', (1920, 1080)); d = ImageDraw.Draw(im); f = font('AlegreyaSans-700', 52); w = f.getlength(text)/2+36
    d.rounded_rectangle((960-w, y-42, 960+w, y+42), 12, fill=(*DARK, 215)); d.text((960, y), text, font=f, fill=SAND, anchor='mm'); im.save(path)
OPEN = [('fight', 38.4, 43.2, FIGHT, 'This village, its quest and its raiders were made in the map editor.', LOW), ('fight', 66, 68.6, FIGHT, None, LOW),
        ('fight', 88.3, 90.5, None, None, MID)]
BLANK = [('blankwalk', 2.0, 3.4, None, 'And here it is in the game.', LOW), ('blankwalk', 5.1, 7.9, None, None, LOW)]
PLAY = [('arrive', 1, 5.9, None, 'Here is the finished map in the game.', LOW),
        ('ask', 1.6, 3, None, 'Talk to the villager by the well.', LOW, .6), ('ask', 7.2, 11.4, None, 'These are the words and answers we typed.', MID, 1),
        ('ask', 13.2, 17.6, None, 'Each answer leads where the script sends it.', MID, 1), ('ask', 19.5, 23.6, None, 'Agreeing sets the flag, and the quest opens.', MID, .6),
        ('camp2', 1.2, 8, None, 'The trigger runs as the party walks over it.', MID, .6),
        ('fight', 10.4, 13.8, FIGHT, 'The raiders fight as a group.', LOW), ('fight', 20.2, 23.8, FIGHT, None, LOW), ('fight', 38.2, 43.4, FIGHT, 'Hadrak casts Magic Missile, one of the spells we gave him.', LOW),
        ('fight', 47.4, 51, FIGHT, '', LOW), ('fight', 65.4, 69, FIGHT, 'He has the 42 hit points we typed.', LOW), ('fight', 86, 87.9, FIGHT, None, LOW), ('fight', 88.3, 92.3, None, 'His When killed message comes up.', MID, 1),
        ('body', 2.3, 5.2, None, 'He drops his staff and the stolen chain.', LOW, .6), ('body', 8.4, 11.4, None, None, LOW),
        ('chest', 2.2, 4, None, 'The chest holds the loot we chose.', LOW, .6), ('chest', 6.6, 9, None, None, LOW), ('chest', 10.6, 14.4, None, 'And here is the sword made on the Items page.', LOW, .5),
        ('reward', 7.5, 11, None, 'With the chain in the pack, there is a new answer.', MID, .8), ('reward', 13.6, 18.2, None, 'The party gets its reward, and the quest is done.', MID, .8), ('reward', 20, 22.4, None, None, LOW)]
def shots(name, rows):
    args, g, last, n = [], '', None, 1; args = []
    holds = [(*r, 0)[6] for r in rows]; rows = [r[:6] for r in rows]  # (the last picture held so many seconds longer)
    for i, (f, a, b, crop, text, y) in enumerate(rows):
        args += ['-ss', str(a), '-t', f'{b-a:.3f}', '-i', f'{GAME}{f}.mkv']
        if text is not None: last = text; lasty = y
        elif last is None or y != lasty: last = None
        p = f'{OUT}{name}-b{i}.png'; band(last, y, p) if last else Image.new('RGBA', (1920, 1080)).save(p)
    k = len(rows)
    for i in range(k): args += ['-i', f'{OUT}{name}-b{i}.png']
    for i, (f, a, b, crop, text, y) in enumerate(rows):
        c = 'crop=%d:%d:%d:%d,scale=1920:1080:flags=lanczos,' % crop if crop else ''
        g += f'[{i}:v]setpts=PTS-STARTPTS,{c}fps=30,tpad=stop_mode=clone:stop_duration={holds[i]},format=yuv444p,setsar=1[a{i}];[a{i}][{k+i}:v]overlay=format=auto,format=yuv420p[v{i}];'
    g += ''.join(f'[v{i}]' for i in range(k)) + f'concat=n={k}:v=1[o]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', g, '-map', '[o]', *ENC, f'{OUT}{name}.mp4'], check=True)
    print(name, round(sum(r[2]-r[1] for r in rows)+sum(holds), 1))
def still(im, secs, out, fo=8):
    im.save(f'{OUT}{out}.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(secs), '-i', f'{OUT}{out}.png', '-vf', f'fade=in:0:10,fade=out:{int(secs*30)-fo}:{fo}', *ENC, f'{OUT}{out}.mp4'], check=True)
def grab(f, t):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{GAME}{f}.mkv', '-frames:v', '1', OUT+'g.png'], check=True); return Image.open(OUT+'g.png')
what = sys.argv[1]
if what == 'open':
    shots('open', OPEN)
    im = Image.new('RGBA', (1920, 1080)); d = ImageDraw.Draw(im)  # the title, over the party walking
    for y, size, face, color, t in ((500, 110, 'MarcellusSC-400', SAND, 'The Map Editor'), (610, 50, 'AlegreyaSans-700', (255, 255, 255), 'A new map from start to finish: land, people, a quest and a fight')):
        d.text((960, y), t, font=font(face, size), fill=color, anchor='mm', stroke_width=3 if size > 99 else 2, stroke_fill=(16, 10, 6))
    im.save(OUT+'title.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-t', '3.3', '-i', GAME+'arrive.mkv', '-i', OUT+'title.png', '-filter_complex', '[0:v]fps=30,gblur=5,colorchannelmixer=rr=.38:gg=.38:bb=.38[v];[v][1:v]overlay,fade=in:0:8,fade=out:91:8,format=yuv420p[o]', '-map', '[o]', *ENC, OUT+'title.mp4'], check=True)
if what == 'blankwalk': shots('blankwalk', BLANK)
if what == 'play': shots('play', PLAY)
if what == 'end':
    im = title(grab('reward', 1), 'Now make one', None, 300); d = ImageDraw.Draw(im)
    for i, t in enumerate(('The map is one small file. Share it, and other players can add it to their game.', 'The guide that comes with the mod, AREA-EDITOR.md, covers all of this and more.', 'Dark Sun: Obsidian Edition')):
        d.text((960, 480+i*100), t, font=font('AlegreyaSans-700', 50), fill=GOLD if i == 2 else (255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(16, 10, 6))
    still(im, 7, 'end', 30)
