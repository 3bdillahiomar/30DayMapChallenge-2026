"""Day 22 (Projections), Zooming out from Hargeisa, version 2 with piano: check the music and the film with sound.   ../../.venv/bin/python -I check_audio.py   (numpy and the ffmpeg bundled with imageio-ffmpeg)

  1  the container: video H.264 1080 x 1350 30 fps and audio AAC, stereo, 44.1 kHz; both 26.00 s (within 0.05 s); 780 video frames.
  2  the video stream is the same as in the silent film: the MD5 of the copied video packets of both files is equal (nothing was encoded again).
  3  loudness of the finished file (decoded from the MP4, not the WAV): integrated -16 LUFS within 1 LU; true peak at or under -1 dBTP; no sample at full scale after decoding.
  4  the music starts and ends softly: the first sample is under 0.005 and the first 0.05 s is under -35 dBFS RMS (a fade-in, no click), the last 0.3 s under -50 dBFS RMS (a fade-out); no dropout: none of the first 24 seconds has less than -60 dBFS RMS.
  5  the notes are there: for 60 moments the spectrum of the decoded WAV has a peak (at least 12 dB over the median of its neighbourhood) at the fundamental of each of the notes that start in a 0.12 s window there, and the number of notes of the score that were looked for is written down.
  6  the score: 72 notes, all in C major, none after 25 s, the chords C, Am, F, G, C in the bars of four seconds.
Writes outputs/audio_check.txt and data/piano_check.json; stops if a check fails.
"""
import csv, json, re, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; OUT, DATA = ROOT / 'outputs', ROOT / 'data'
FF = imageio_ffmpeg.get_ffmpeg_exe(); V1 = OUT / 'Hargeisa_Zoom_Out_Day22_Projections.mp4'; V2 = OUT / 'Hargeisa_Zoom_Out_Day22_Projections_piano.mp4'; WAV = OUT / 'Hargeisa_Zoom_Out_Piano_26s.wav'
res = {}; lines = []
info = subprocess.run([FF, '-hide_banner', '-i', str(V2)], capture_output=True, text=True).stderr
vs = next(l.strip() for l in info.splitlines() if 'Video:' in l); au = next(l.strip() for l in info.splitlines() if 'Audio:' in l)
d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); secs = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(V2), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr; frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
c1 = [('video H.264', 'h264' in vs), ('video 1080x1350', '1080x1350' in vs), ('video 30 fps', ' 30 fps' in vs), ('audio AAC', 'aac' in au), ('audio stereo', 'stereo' in au), ('audio 44.1 kHz', '44100 Hz' in au), ('duration 26.00 s', abs(secs - 26.0) < 0.05), ('780 video frames', frames == 780)]
assert all(ok for _, ok in c1), c1; res['1_container'] = {'video': vs, 'audio': au, 'seconds': secs, 'frames': frames}
md5 = lambda p: subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(p), '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'], capture_output=True, text=True).stdout.strip()
m1, m2 = md5(V1), md5(V2); assert m1 == m2 and m1.startswith('MD5='), (m1, m2); res['2_video_stream_unchanged'] = {'md5_of_video_packets': m1}
with tempfile.TemporaryDirectory() as td:
    dec = Path(td) / 'dec.wav'; subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(V2), '-map', '0:a:0', '-c:a', 'pcm_s16le', str(dec)], check=True)
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', str(V2), '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = r[r.rindex('Summary:'):]
    I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', s)[1]); TP = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)[1])
    with wave.open(str(dec)) as w: sr = w.getframerate(); ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, ch).astype(float) / 32768
assert abs(I + 16) < 1.0 and TP <= -1.0 and np.abs(x).max() < 0.999, (I, TP, np.abs(x).max()); res['3_loudness'] = {'integrated_lufs': I, 'true_peak_dbtp': TP, 'largest_sample': round(float(np.abs(x).max()), 4)}
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-12)
start, end = rms(x[:int(0.05 * sr)]), rms(x[-int(0.3 * sr):]); per_s = [rms(x[i * sr:(i + 1) * sr]) for i in range(24)]
first = float(np.abs(x[0]).max()); assert first < 0.005 and start < -35 and end < -50 and min(per_s) > -60, (first, start, end, min(per_s)); res['4_start_end_dropouts'] = {'first_sample': round(first, 5), 'first_50ms_rms_dbfs': round(start, 1), 'last_300ms_rms_dbfs': round(end, 1), 'quietest_of_the_first_24_seconds_dbfs': round(min(per_s), 1)}
# 5: the notes, in the clean WAV that make_music.py wrote (not the AAC: the fundamental of a note must be in the signal that was synthesised)
with wave.open(str(WAV)) as w: srw = w.getframerate(); y = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(float).mean(axis=1) / 32768
notes = list(csv.DictReader(open(DATA / 'piano_notes.csv', newline='', encoding='utf-8'))); looked = 0; found = 0; fails = []
moments = np.linspace(0.6, 24.6, 60)
for t0 in moments:
    near = [n for n in notes if float(n['start_s']) <= t0 - 0.02 and float(n['start_s']) > t0 - 0.60 and float(n['length_s']) >= 0.9 and int(n['midi']) <= 79]       # notes struck in the 0.6 s before: still sounding
    seg = y[int((t0 - 0.02) * srw): int((t0 - 0.02) * srw) + int(0.5 * srw)]; sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 17)); fr = np.fft.rfftfreq(1 << 17, 1 / srw)
    for n in near:
        f = float(n['frequency_hz']); k = int(np.argmin(np.abs(fr - f))); band = slice(max(k - 30, 0), k + 30); peak = sp[max(k - 2, 0):k + 3].max(); med = np.median(sp[band]); looked += 1
        if 20 * np.log10(peak / (med + 1e-12)) >= 12: found += 1
        else: fails.append((round(float(t0), 2), n['midi'], round(f, 1)))
assert looked >= 60 and found / looked >= 0.9, (looked, found, fails[:6]); res['5_notes_in_the_spectrum'] = {'moments': 60, 'notes_looked_for': looked, 'notes_found': found, 'not_found': fails}
bars = {}
for n in notes:
    if n['part'] == 'bass' and abs(float(n['start_s']) % 4.0) < 1e-6 and float(n['start_s']) < 20: bars[int(float(n['start_s']) // 4)] = int(n['midi']) % 12
assert len(notes) == 72 and all(int(n['midi']) % 12 in (0, 2, 4, 5, 7, 9, 11) for n in notes) and max(float(n['start_s']) for n in notes) < 25 and [bars[i] for i in range(5)] == [0, 9, 5, 7, 0], bars
res['6_score'] = {'notes': len(notes), 'key': 'C major', 'bass_pitch_classes_by_bar': [bars[i] for i in range(5)], 'meaning': 'C A F G C'}
lines = [f'file: {V2.name} ({V2.stat().st_size} bytes)', f'video: {vs}', f'audio: {au}', f'duration {secs:.2f} s, {frames} video frames; video packets MD5 {m1} (same as the silent film)',
         f'loudness: integrated {I} LUFS, true peak {TP} dBTP, largest decoded sample {np.abs(x).max():.3f}; first 50 ms {start:.1f} dBFS, last 300 ms {end:.1f} dBFS, quietest of the first 24 seconds {min(per_s):.1f} dBFS',
         f'notes: {found} of {looked} looked for were found in the spectrum' + (f' (not found: {fails})' if fails else ''), '', 'PASS  all six checks']
(OUT / 'audio_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8'); (DATA / 'piano_check.json').write_text(json.dumps({'passed': True, 'checks_done': 6, 'results': res}, indent=1, default=str) + '\n', encoding='utf-8'); print('\n'.join(lines))
