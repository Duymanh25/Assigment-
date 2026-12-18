#!/usr/bin/env python3
"""Bước 3: ghép video.

- Mỗi shot: ảnh 4K → clip 1080p 30 fps, zoom chậm (vào/ra xen kẽ) cho có chuyển động.
- Nối các clip, ghép giọng đọc (chuẩn hóa âm lượng), cháy phụ đề, mờ dần đầu/cuối.
- Nếu có footage/<mã shot>.mp4 (quay màn hình thật) hoặc .png/.jpg (ảnh chụp thật), dùng nó thay cho hình minh họa.
Kết quả: claude-tu-con-so-0_ban-dung.mp4 (trong thư mục video/)
"""
import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out'
CLIPS = OUT / 'clips'
CLIPS.mkdir(exist_ok=True)
FPS = 30

def run(cmd):
    subprocess.run(cmd, check=True)

def clip(k, s):
    n = max(1, round(s['dur'] * FPS))
    dst = CLIPS / f"{k:03d}.mp4"
    real = ROOT / 'footage' / f"{s['id']}.mp4"
    if real.exists():
        # Có video quay màn hình thật cho shot này: lấy đúng độ dài shot,
        # thiếu thì giữ khung cuối, thừa thì cắt bớt.
        vf = (f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#15161a,"
              f"fps={FPS},tpad=stop_mode=clone:stop_duration={s['dur'] + 1:.2f},format=yuv420p")
        run(['ffmpeg', '-v', 'error', '-y', '-i', str(real), '-an', '-frames:v', str(n), '-vf', vf,
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', str(dst)])
        return dst
    src, pre = OUT / 'frames' / f"{s['id']}.png", ''
    for ext in ('png', 'jpg'):
        img = ROOT / 'footage' / f"{s['id']}.{ext}"
        if img.exists():   # ảnh chụp thật thay cho hình minh họa
            src = img
            pre = "scale=3840:2160:force_original_aspect_ratio=decrease,pad=3840:2160:(ow-iw)/2:(oh-ih)/2:color=white,"
            break
    if dst.exists() and dst.stat().st_mtime > max(src.stat().st_mtime, (OUT / 'timing.json').stat().st_mtime):
        return dst         # clip còn mới, không cần dựng lại
    zin = k % 2 == 0
    amt = 0.06 if s['v'] == 'card' or s['kind'] in ('GFX', 'TXT') else 0.04
    z = f"1+{amt}*on/{n}" if zin else f"{1 + amt}-{amt}*on/{n}"
    vf = (pre + f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps={FPS},"
          "format=yuv420p")
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', str(src),
         '-frames:v', str(n), '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', str(dst)])
    return dst

def main():
    t = json.loads((OUT / 'timing.json').read_text(encoding='utf8'))
    shots = t['shots']
    # khung hình 4K card dùng v='card' sau khi thay MC; timing.json vẫn ghi v gốc
    for s in shots:
        if s['v'] == 'mc':
            s['v'] = 'card'
    with ThreadPoolExecutor(2) as ex:
        files = list(ex.map(lambda a: clip(*a), enumerate(shots)))
    (OUT / 'list.txt').write_text(''.join(f"file '{f}'\n" for f in files))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(OUT / 'list.txt'),
         '-c', 'copy', str(OUT / 'video_noaudio.mp4')])
    total = t['total']
    fonts = ROOT / 'fonts'
    vf = (f"ass={OUT / 'subs.ass'}:fontsdir={fonts},"
          f"fade=t=in:st=0:d=0.6,fade=t=out:st={total - 1.2:.2f}:d=1.2")
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.3,"
          f"afade=t=out:st={total - 1.2:.2f}:d=1.2")
    dst = ROOT / 'claude-tu-con-so-0_ban-dung.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'video_noaudio.mp4'), '-i', str(OUT / 'narration.wav'),
         '-vf', vf, '-af', af, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
         '-tune', 'stillimage', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart',
         '-shortest', str(dst)])
    print('Xong:', dst)

if __name__ == '__main__':
    main()
