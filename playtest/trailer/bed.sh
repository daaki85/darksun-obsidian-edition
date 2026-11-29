#!/bin/sh
# bed7.sh D OUT: the v7 music bed, D seconds: CIN 26 (the title card's hit at 12 s), Ravager's Track02 under its
# first shots, RES 12 under the montage, Track02 again from 8 s under the Ravager section; 3-6 s crossfades
D=$1; T2=/tmp/playtest/rav/MUSIC/Track02.ogg; M=/tmp/trailer/music
ffmpeg -loglevel error -y -ss 21.1 -i $M/CIN_26.wav -i $T2 -i $M/RES_12.wav -ss 8 -i $T2 -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:27.5,volume=2.5dB,afade=t=out:st=24.5:d=3[c];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:10.5,afade=t=in:d=2,afade=t=out:st=6.5:d=4,adelay=25000|25000[t];
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:100.5,volume=-3dB,afade=t=in:d=3,afade=t=out:st=94.5:d=6,adelay=31500|31500[r];
[3:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=5,adelay=126000|126000[u];
[c][t][r][u]amix=inputs=4:normalize=0:duration=longest,atrim=0:$D,afade=t=out:st=$(echo "$D-6" | bc):d=6,alimiter=limit=0.95[o]" -map "[o]" -c:a pcm_s16le $2
