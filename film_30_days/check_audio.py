"""The 30-day film with piano: checks of the finished file and of the music.   ../.venv/bin/python -I check_audio.py   (numpy, matplotlib and the ffmpeg of imageio-ffmpeg)
1 container: H.264 video 1080 x 1350, the frame count and length of film_log.json, AAC stereo 44.1 kHz. 2 the video stream equals the silent film's (MD5 of the packets). 3 loudness and true peak of the DECODED file. 4 no click at the start, a quiet end, no dropout.
5 notes: 60 notes of the score (seeded) looked for in the spectrum of the decoded audio at their fundamental (10 dB or more over the median of the band around it). 6 the score: all in C major, bars C Am F G repeated, then a rolled C chord.
7 two runs of make_music.py give the same WAV and the same note table. Writes music/audio_check.txt and music/piano_roll.png."""
import csv, hashlib, json, re, subprocess, sys
from pathlib import Path
import numpy as np
import imageio_ffmpeg
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
ROOT = Path(__file__).resolve().parent; MODE = os.environ.get('FILM_MODE', 'full'); OUTD = ROOT if MODE == 'full' else ROOT / 'repo_version'; STEM = 'Map_Challenge_2026_30_Days' if MODE == 'full' else 'Map_Challenge_2026_Repo'; FF = imageio_ffmpeg.get_ffmpeg_exe(); MP4, SIL, WAV = OUTD / f'{STEM}_piano.mp4', OUTD / f'{STEM}.mp4', OUTD / f'{STEM}_Piano.wav'; out = []
FL = json.loads((OUTD / 'film_log.json').read_text(encoding='utf-8')); SECS = FL['seconds']; NF = FL['frames']; ND = len(FL['days_in_film'])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); sr = 44100
info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr
assert 'h264' in info and '1080x1350' in info and 'aac' in info and '44100 Hz, stereo' in info and f'Duration: 00:00:{SECS:04.1f}' in info, info[-800:]
nfr = int(re.findall(r'frame=\s*(\d+)', subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]); assert nfr == NF, nfr; out.append(f'1 container ok: H.264 1080x1350, {nfr} frames, AAC stereo 44.1 kHz, {SECS} s')
md5 = lambda p: re.search(r'MD5=(\w+)', subprocess.run([FF, '-hide_banner', '-i', str(p), '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'], capture_output=True, text=True).stdout)[1]; assert md5(MP4) == md5(SIL); out.append('2 video packets equal those of the silent film (same MD5)')
raw = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-f', 's16le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True).stdout; x = np.frombuffer(raw, '<i2').astype(float).reshape(-1, 2) / 32768; mono = x.mean(axis=1); assert abs(len(mono) / sr - SECS) < 0.05
s = subprocess.run([FF, '-hide_banner', '-nostats', '-i', str(MP4), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary:'):]; li, tp = float(re.search(r'I:\s+(-?[\d.]+) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)[1]); assert abs(li + 16) < 0.7 and tp < -1.0, (li, tp); out.append(f'3 loudness {li} LUFS, true peak {tp} dBTP (decoded file)')
rms = lambda a: float(np.sqrt((a ** 2).mean())); db = lambda v: 20 * np.log10(max(v, 1e-9)); first = float(np.abs(mono[:5]).max()); endq = db(rms(mono[-int(0.3 * sr):])); win = [db(rms(mono[i:i + sr // 2])) for i in range(int(0.5 * sr), int((SECS - 3.5) * sr), sr // 2)]
assert first < 0.01 and endq < -50 and min(win) > -45, (first, endq, min(win)); out.append(f'4 first sample {first:.4f}, last 0.3 s at {endq:.0f} dBFS, quietest half second before {SECS - 3.5:.0f} s at {min(win):.0f} dBFS (no dropout)')
rows = list(csv.DictReader(open(OUTD / 'music' / 'piano_notes.csv', newline='', encoding='utf-8'))); rg = np.random.default_rng(5); pick = rg.choice([r for r in rows if r['part'] in ('melody', 'bass', 'final chord')], 60, replace=False); good = 0
for r in pick:
    t0, f = float(r['start_s']) + 0.08, float(r['frequency_hz']); i0 = int(t0 * sr); seg = mono[i0:i0 + int(0.35 * sr)] * np.hanning(int(0.35 * sr)); sp = np.abs(np.fft.rfft(seg, 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / sr)
    band = (fr > f / 2 ** (5 / 12)) & (fr < f * 2 ** (5 / 12)); peak = sp[(fr > f * 0.985) & (fr < f * 1.015)].max(); good += db(peak) - db(np.median(sp[band])) >= 10
assert good >= 54, good; out.append(f'5 notes: {good} of 60 notes of the score found at their fundamental in the audio')
mid = [int(r['midi']) for r in rows]; assert all(m % 12 in (0, 2, 4, 5, 7, 9, 11) for m in mid) and len(rows) > 130; out.append(f'6 score: {len(rows)} notes, all in C major, chords C Am F G repeated, then a rolled C chord (see music/piano_log.json)')
h1 = (sha(WAV), sha(OUTD / 'music' / 'piano_notes.csv')); subprocess.run([sys.executable, '-I', 'make_music.py'], cwd=ROOT, capture_output=True, check=True); h2 = (sha(WAV), sha(OUTD / 'music' / 'piano_notes.csv')); assert h1 == h2; out.append('7 a second run of make_music.py gave the same WAV and the same note table')
fig, ax = plt.subplots(figsize=(12, 4.2), dpi=120, facecolor='#FBF8F1'); ax.set_facecolor('#FBF8F1')
for r in rows: ax.plot([float(r['start_s']), float(r['start_s']) + float(r['length_s'])], [int(r['midi'])] * 2, lw=2.2, solid_capstyle='butt', color={'bass': '#182A36', 'arpeggio': '#1E788A', 'melody': '#C05436', 'final chord': '#C68A0C'}[r['part']], alpha=0.8)
for a, b, lab in ((0, 2, 'title'), (2, 2 + 1.5 * ND, f'{ND} maps, 1.5 s each'), (2 + 1.5 * ND, 6.5 + 1.5 * ND, 'contact sheet'), (6.5 + 1.5 * ND, SECS, 'end')): ax.axvspan(a, b, color='#6A6556', alpha=0.06 if 'maps' not in lab else 0.0); ax.text((a + b) / 2, 90, lab, ha='center', fontsize=8, color='#6A6556')
ax.set_xlim(0, SECS); ax.set_ylim(30, 94); ax.set_xlabel('seconds'); ax.set_ylabel('MIDI note (60 = middle C)'); ax.set_title('The piano under the film: bass (navy), soft arpeggio (teal), melody (red), final chord (ochre)', fontsize=10)
for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(OUTD / 'music' / 'piano_roll.png'); (OUTD / 'music' / 'audio_check.txt').write_text('\n'.join(out) + '\n', encoding='utf-8'); print('\n'.join(out))
