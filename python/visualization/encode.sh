#!/bin/bash
set -eu
cd assets/animations
name=naca0012_hero_3d
src=../../work/intermediate.mp4
ffmpeg -loglevel error -y -i "$src" -vf "fps=14,scale=800:-2:flags=lanczos,split[x][y];[x]palettegen=max_colors=88[p];[y][p]paletteuse=dither=none" -loop 0 "$name.gif"
ffmpeg -loglevel error -y -i "$src" -vf scale=1920:-2 -c:v libvpx-vp9 -crf 23 -b:v 0 -row-mt 1 -threads 5 -speed 5 "$name.webm"
ffmpeg -loglevel error -y -i "$src" -c:v libx264 -threads 6 -preset fast -crf 22 -maxrate 5100k -bufsize 5800k -movflags +faststart "$name.mp4"
