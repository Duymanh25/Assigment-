#!/usr/bin/env python3
"""Bước 1: căn thời gian cho video.

- Đọc lời dẫn của 14 phân đoạn (text/loi-doc.json) và giọng đọc có sẵn (audio/sNN.mp3).
- Với phân đoạn có giọng: tìm khoảng lặng, kéo dài chỗ nghỉ giữa câu thêm một chút cho dễ nghe.
- Với phân đoạn chưa có giọng: ước lượng độ dài theo tốc độ đọc đo được, để trống tiếng.
- Chia thời lượng phân đoạn cho các shot theo storyboard, khớp điểm cắt vào chỗ hết câu.
- Xuất: out/narration.wav, out/subs.ass, out/timing.json
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUT = ROOT / 'out'
OUT.mkdir(exist_ok=True)
SR = 44100
LEAD, TAIL = 0.5, 0.9          # giây đệm đầu/cuối mỗi phân đoạn
EXTRA_PAUSE = 0.28             # chèn thêm vào mỗi chỗ nghỉ giữa câu
CPS = 16.6                     # ký tự/giây, đo từ các file giọng đã có

def storyboard_shots():
    js = r'''
const s=require("fs").readFileSync(process.argv[1],"utf8");
const i=s.indexOf("const RAW=");const j=s.indexOf("];",i);
const RAW=eval(s.slice(i+10,j+1));
console.log(JSON.stringify(RAW.map(r=>({id:r[0],tc:r[1],kind:r[2],v:r[3].v}))));'''
    out = subprocess.run(['node', '-e', js, str(REPO / 'storyboard/index.html')],
                         capture_output=True, text=True, check=True).stdout
    shots = json.loads(out)
    secs = [int(s['tc'][:2]) * 60 + int(s['tc'][3:]) for s in shots]
    for k, s in enumerate(shots):
        s['plan'] = (secs[k + 1] if k + 1 < len(secs) else 900) - secs[k]
        s['scene'] = int(s['id'].split('.')[0])
    return shots

def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR),
                          '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def pauses(x, win=0.01, thr_db=-38, min_len=0.1):
    n = int(SR * win)
    fr = x[:len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    quiet = db < thr_db
    runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - k) * win >= min_len:
                runs.append((k * win, j * win))
            k = j
        else:
            k += 1
    return runs

def split_sentences(t):
    parts = re.split(r'(?<=[.!?…])\s+(?=[^a-zà-ỹ])', t.strip())
    return [p for p in parts if p]

def display_text(scene, t):
    t = t.replace('claude chấm ai', 'claude.ai')
    if scene == 14:
        t = t.replace('công thức năm chữ', 'công thức V-B-N-Y-Đ')
    return t.replace('Tùy chỉnh, rồi chọn Skills', 'Tùy chỉnh → Skills')

def chunk(sent, maxc=78):
    """Cắt câu dài thành các dòng phụ đề ngắn, ưu tiên cắt ở dấu phẩy/hai chấm."""
    if len(sent) <= maxc:
        return [sent]
    pieces = re.split(r'(?<=[,:;])\s+', sent)
    out, cur = [], ''
    for p in pieces:
        if cur and len(cur) + 1 + len(p) > maxc:
            out.append(cur); cur = p
        else:
            cur = (cur + ' ' + p).strip()
    if cur:
        out.append(cur)
    final = []
    for o in out:                       # vẫn quá dài thì cắt theo từ
        while len(o) > maxc + 20:
            cut = o.rfind(' ', 0, maxc)
            final.append(o[:cut]); o = o[cut + 1:]
        final.append(o)
    return final

def main():
    texts = json.loads((ROOT / 'text/loi-doc.json').read_text(encoding='utf8'))
    shots = storyboard_shots()
    audio_all, cues, scenes, t0 = [], [], [], 0.0
    for sc in range(1, 15):
        tts = texts[str(sc)]
        sents = split_sentences(display_text(sc, tts))
        f = ROOT / f'audio/s{sc:02d}.mp3'
        if f.exists():
            x = decode(f)
            runs = pauses(x)
            # bỏ khoảng lặng ở đầu và cuối file
            body = [r for r in runs if r[0] > 0.05 and r[1] < len(x) / SR - 0.05]
            segs, pos, ends = [], 0, []
            for a, b in body:
                cut = int((a + b) / 2 * SR)
                segs.append(x[pos:cut]); pos = cut
                add = EXTRA_PAUSE if b - a >= 0.26 else 0.0
                segs.append(np.zeros(int(add * SR), np.float32))
            segs.append(x[pos:])
            # tính lại thời điểm các chỗ nghỉ sau khi chèn
            shift, mids = 0.0, []
            for a, b in body:
                add = EXTRA_PAUSE if b - a >= 0.26 else 0.0
                mids.append(((a + b) / 2 + shift + add / 2, b - a))
                shift += add
            y = np.concatenate(segs)
            dur_voice = len(y) / SR
            voiced = True
        else:
            y = None
            dur_voice = len(tts) / CPS + EXTRA_PAUSE * len(sents)
            mids = []
            voiced = False
        dur = LEAD + dur_voice + TAIL
        # căn câu: ước lượng theo tỉ lệ ký tự rồi bám vào chỗ nghỉ gần nhất
        total = sum(len(s) for s in sents)
        cand = sorted(m for m, ln in mids if ln >= 0.2)
        bounds, acc, prev = [0.0], 0, 0.0
        for s in sents[:-1]:
            acc += len(s)
            est = dur_voice * acc / total
            near = [c for c in cand if c > prev + 0.6]
            if near:
                c = min(near, key=lambda c: abs(c - est))
                if abs(c - est) < 3.0:
                    est = c
            bounds.append(est); prev = est
        bounds.append(dur_voice)
        for s, a, b in zip(sents, bounds[:-1], bounds[1:]):
            lines = chunk(s)
            tl = sum(len(l) for l in lines)
            pa = a
            allm = [m for m, ln in mids]
            for li, l in enumerate(lines):
                pb = pa + (b - a) * len(l) / tl
                if li < len(lines) - 1:        # ngắt dòng giữa câu: bám vào khoảng nghỉ ngắn gần nhất
                    near = [c for c in allm if pa + 0.8 < c < b - 0.8]
                    if near:
                        c = min(near, key=lambda c: abs(c - pb))
                        if abs(c - pb) < 1.2:
                            pb = c
                cues.append((t0 + LEAD + pa, t0 + LEAD + pb, l))
                pa = pb
        audio_all.append(np.zeros(int(LEAD * SR), np.float32))
        audio_all.append(y if y is not None else np.zeros(int(dur_voice * SR), np.float32))
        audio_all.append(np.zeros(int(TAIL * SR), np.float32))
        # độ dài phải khớp mẫu âm thanh thật để không lệch dần
        dur = sum(len(a) for a in audio_all[-3:]) / SR
        # chia shot
        ss = [s for s in shots if s['scene'] == sc]
        plan = sum(s['plan'] for s in ss)
        cut_pts = [t0 + LEAD + b for b in bounds[1:-1]]
        start = t0
        for k, s in enumerate(ss):
            if k == len(ss) - 1:
                end = t0 + dur
            else:
                end = start + dur * s['plan'] / plan
                near = [c for c in cut_pts if start + 1.5 < c < t0 + dur - 1.5]
                if near:
                    c = min(near, key=lambda c: abs(c - end))
                    if abs(c - end) < 2.5:
                        end = c
            s['start'], s['dur'] = round(start, 3), round(end - start, 3)
            s['voiced'] = voiced
            start = end
        scenes.append({'scene': sc, 'start': round(t0, 3), 'dur': round(dur, 3), 'voiced': voiced})
        t0 += dur
    wav = np.concatenate(audio_all)
    pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    str(OUT / 'narration.wav')], input=pcm, check=True)
    write_ass(cues, scenes)
    (OUT / 'timing.json').write_text(json.dumps({'total': round(t0, 3), 'scenes': scenes, 'shots': shots},
                                                ensure_ascii=False, indent=1), encoding='utf8')
    m, s = divmod(t0, 60)
    print(f'Tổng thời lượng: {int(m)}:{s:04.1f} · {len(cues)} dòng phụ đề · '
          f'có giọng: {[x["scene"] for x in scenes if x["voiced"]]}')

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'

def write_ass(cues, scenes):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Be Vietnam Pro Medium,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H50000000,0,0,0,0,100,100,0,0,3,14,0,2,160,160,70,1
Style: Wait,Be Vietnam Pro Medium,44,&H0099E6FF,&H00FFFFFF,&H00000000,&H50000000,0,0,0,0,100,100,0,0,3,14,0,2,160,160,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def voiced_at(t):
        for s in scenes:
            if s['start'] <= t < s['start'] + s['dur']:
                return s['voiced']
        return True
    rows = [f'Dialogue: 0,{ts(a)},{ts(b - 0.02)},{"Sub" if voiced_at(a) else "Wait"},,0,0,0,,{l}'
            for a, b, l in cues]
    (OUT / 'subs.ass').write_text(head + '\n'.join(rows) + '\n', encoding='utf8')

if __name__ == '__main__':
    main()
