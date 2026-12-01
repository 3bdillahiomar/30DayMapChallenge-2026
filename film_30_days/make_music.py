"""#30DayMapChallenge 2026 | the 30-day film with piano. Step 1: compose and synthesise the music, put it under the film.   ../.venv/bin/python -I make_music.py   (numpy and the ffmpeg bundled with imageio-ffmpeg; no network)

An original piece of 53.5 seconds for solo piano, written here as a list of notes and played by an additive synthesiser written here (the method of the Day 22 film): no sample, no recording and no melody of anyone else's is used, so there is nothing to license or credit; no claim is made on it either.
Time is in beats of 0.75 s (80 beats per minute), bars of four beats (3 s). The film is 2 s of title, 30 maps of 1.5 s (2 to 47 s), a contact sheet (47 to 51.5 s) and an end card (to 53.5 s); the piece follows it:
  bars 1-16 (0 to 48 s): the chords C - Am - F - G four times, all in C major; a low bass note on the first beat of a bar and the fifth on the third beat, soft eighth-note arpeggios, a melody above that is new in each round (sparse, moving, highest, back to quiet);
  the playing grows from soft (velocity 0.50) to fuller (0.90) over the 48 s; at 48 s (the contact sheet) a C major chord is rolled from the bottom and left to ring, a high C like a bell at 50.6 s; a fade-in of 0.3 s and a fade-out over the last 2.3 s.
Synthesis: every note is 12 partials with a slight stretch, strings in pairs detuned by 0.03 per cent, a decay that is slower for low notes and for the first partials, a hammer thump, a soft pedal tail, a room made of damped noise. Loudness: -16 LUFS integrated (EBU R128) with the true peak under -1 dB.
Writes Map_Challenge_2026_30_Days_Piano.wav, music/piano_notes.csv, music/piano_log.json, and Map_Challenge_2026_30_Days_piano.mp4: the silent film (left untouched) with the video stream COPIED and the music as AAC 192 kb/s, 44.1 kHz, stereo."""
import csv, json, math, os, re, subprocess, wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; MODE = os.environ.get('FILM_MODE', 'full'); OUTD = ROOT if MODE == 'full' else ROOT / 'repo_version'; STEM = 'Map_Challenge_2026_30_Days' if MODE == 'full' else 'Map_Challenge_2026_Repo'; MUS = OUTD / 'music'; MUS.mkdir(exist_ok=True)
FL = json.loads((OUTD / 'film_log.json').read_text(encoding='utf-8')); SECONDS = FL['seconds']; NDAYS = len(FL['days_in_film']); ROLL_BAR = round((2 + 1.5 * NDAYS) / 3.0)   # the chord is rolled when the maps end and the contact sheet starts (bar 16, 48 s, for 30 maps)
SR, BEAT = 44100, 0.75; FF = imageio_ffmpeg.get_ffmpeg_exe(); rng = np.random.default_rng(30)
CHORDS = {'C': dict(bass=(36, 43), tones=[60, 64, 67, 72]), 'Am': dict(bass=(33, 40), tones=[57, 60, 64, 69]), 'F': dict(bass=(41, 48), tones=[57, 60, 65, 69]), 'G': dict(bass=(43, 50), tones=[59, 62, 67, 71])}
CYCLE = ['C', 'Am', 'F', 'G']; ARP = [0, 1, 2, 3, 2, 1, 2, 1]
MEL = [  # four rounds of four bars: (beat in the bar, length, MIDI)
    [[(0, 2, 76), (2, 2, 74)], [(0, 2, 72), (2, 2, 69)], [(0, 2, 72), (2, 2, 74)], [(0, 3, 71), (3, 1, 74)]],
    [[(0, 1, 76), (1, 1, 79), (2, 2, 76)], [(0, 1, 72), (1, 1, 76), (2, 2, 74)], [(0, 1.5, 77), (1.5, 0.5, 76), (2, 2, 72)], [(0, 1, 74), (1, 1, 71), (2, 2, 74)]],
    [[(0, 1, 79), (1, 1, 81), (2, 2, 79)], [(0, 1, 81), (1, 1, 79), (2, 2, 76)], [(0, 2, 77), (2, 2, 76)], [(0, 1, 74), (1, 1, 79), (2, 2, 79)]],
    [[(0, 2, 76), (2, 2, 79)], [(0, 2, 76), (2, 2, 72)], [(0, 2, 77), (2, 2, 72)], [(0, 1.5, 74), (1.5, 0.5, 71), (2, 2, 67)]]]
notes = []; vel_at = lambda beat: 0.50 + 0.40 * min(max(beat / (4.0 * ROLL_BAR), 0.0), 1.0)
for b in range(ROLL_BAR):
    name = CYCLE[b % 4]; c = CHORDS[name]; s0 = 4.0 * b
    notes.append((s0, 3.6, c['bass'][0], vel_at(s0) * 0.95, 'bass')); notes.append((s0 + 2.0, 1.9, c['bass'][1], vel_at(s0) * 0.72, 'bass'))
    for k, idx in enumerate(ARP): beat = s0 + 0.5 * k; notes.append((beat, 0.9, c['tones'][idx], vel_at(beat) * 0.62 * (1.0 if k % 2 == 0 else 0.8) * (1.0 + 0.04 * rng.standard_normal()), 'arpeggio'))
    for bt, ln, m in MEL[b // 4][b % 4]: notes.append((s0 + bt, ln, m, vel_at(s0 + bt) * 0.92, 'melody'))
for k, (bt, m) in enumerate([(0.0, 36), (0.16, 43), (0.32, 52), (0.48, 59), (0.64, 64), (0.80, 67), (0.96, 72)]): notes.append((4.0 * ROLL_BAR + bt, 7.0, m, 0.80 - 0.02 * k, 'final chord'))
notes.append((4.0 * ROLL_BAR + 2.8, 4.0, 84, 0.42, 'final chord')); notes.sort(key=lambda n: (n[0], n[2]))
assert max(n[0] for n in notes) * BEAT < SECONDS and all(n[2] % 12 in (0, 2, 4, 5, 7, 9, 11) for n in notes)             # inside the film; in the key of C major (no sharps or flats)
midi_hz = lambda m: 440.0 * 2 ** ((m - 69) / 12); NPART = 12
def piano_note(m, dur, vel):
    f = midi_hz(m); tau1 = 7.0 * (f / 65.41) ** -0.55; L = dur + 1.6; n = int(L * SR); t = np.arange(n) / SR; B = 3.0e-4; out_l = np.zeros(n); out_r = np.zeros(n); pan = min(max((m - 60) / 48.0 * 0.5, -0.5), 0.5)
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.9))
    for sdet, side in ((-0.0003, 0.0), (0.0003, 1.0)):
        sig = np.zeros(n)
        for k in range(1, NPART + 1):
            fk = k * f * math.sqrt(1 + B * k * k) * (1 + sdet)
            if fk > 14000: break
            a = k ** -1.1 * (0.45 + 0.55 * abs(math.sin(math.pi * k * 0.12))) * vel ** (0.3 * (k - 1)); sig += a * np.exp(-t / (tau1 / (1 + 0.55 * (k - 1)))) * np.sin(2 * math.pi * fk * t + rng.uniform(0, 2 * math.pi))
        sig *= rel * np.minimum(t / 0.002, 1.0); g = 0.12 if side == 0 else -0.12; out_l += sig * (0.5 + g) * (1 - pan); out_r += sig * (0.5 - g) * (1 + pan)
    kh = int(0.012 * SR); th = rng.standard_normal(kh) * np.exp(-np.arange(kh) / (0.003 * SR)); th = np.convolve(th, np.ones(8) / 8, mode='same'); out_l[:kh] += 0.05 * vel * th; out_r[:kh] += 0.05 * vel * th
    return np.column_stack([out_l, out_r]) * vel ** 0.7
N = int(SECONDS * SR); dry = np.zeros((N, 2))
for bt, ln, m, v, part in notes: s = int(round(bt * BEAT * SR)); y = piano_note(m, ln * BEAT, float(np.clip(v, 0.2, 1.0))); e = min(s + len(y), N); dry[s:e] += y[:e - s]
irn = int(2.0 * SR); ti = np.arange(irn) / SR; ir = np.zeros((irn, 2))
for ch in range(2):
    nz = rng.standard_normal(irn); sp = np.fft.rfft(nz); sp *= 1.0 / (1.0 + (np.fft.rfftfreq(irn, 1 / SR) / 5000.0) ** 2); ir[:, ch] = np.fft.irfft(sp, irn) * np.exp(-ti * 6.9 / 1.6) * np.minimum(ti / 0.015, 1.0)
ir /= np.sqrt((ir ** 2).sum(axis=0).max()); nfft = 1 << int(math.ceil(math.log2(N + irn))); wet = np.column_stack([np.fft.irfft(np.fft.rfft(dry[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[:N] for c in range(2)])
mix = 0.85 * dry + 0.30 * wet * (np.abs(dry).max() / max(np.abs(wet).max(), 1e-9)) * 0.5; t = np.arange(N) / SR
mix *= (np.minimum(t / 0.3, 1.0) * np.where(t > SECONDS - 2.3, 0.5 + 0.5 * np.cos(math.pi * np.clip((t - (SECONDS - 2.3)) / 2.3, 0, 1)), 1.0))[:, None]
def write_wav(path, x):
    with wave.open(str(path), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def measure(path):
    s = subprocess.run([FF, '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary:'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)[1])
WAV = OUTD / f'{STEM}_Piano.wav'; x = mix / np.abs(mix).max() * 0.5; write_wav(WAV, x); i0, p0 = measure(WAV); x = x * 10 ** ((-16.0 - i0) / 20); write_wav(WAV, x); i1, p1 = measure(WAV); assert abs(i1 + 16.0) < 0.5 and p1 <= -1.0, (i1, p1)
reg = lambda m: 'low' if m < 48 else 'middle' if m < 72 else 'high'
with open(MUS / 'piano_notes.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['start_s', 'length_s', 'midi', 'frequency_hz', 'velocity', 'part', 'register'])
    for bt, ln, m, v, part in notes: w.writerow([round(bt * BEAT, 3), round(ln * BEAT, 3), m, round(midi_hz(m), 3), round(float(np.clip(v, 0.2, 1.0)), 3), part, reg(m)])
log = {'seconds': SECONDS, 'sample_rate': SR, 'notes': len(notes), 'chords': [CYCLE[b % 4] for b in range(ROLL_BAR)] + ['C (rolled, rings)'], 'tempo_bpm': 80, 'integrated_loudness_lufs': i1, 'sample_peak_dbfs': p1, 'gain_db': round(-16.0 - i0, 3), 'key': 'C major (no sharps or flats)', 'method': 'original score and additive synthesis written in make_music.py; no sample, no recording', 'seed': 30}
(MUS / 'piano_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
SRC, DST = OUTD / f'{STEM}.mp4', OUTD / f'{STEM}_piano.mp4'
r = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(SRC), '-i', str(WAV), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2', '-t', str(SECONDS), '-fflags', '+bitexact', '-flags:a', '+bitexact', '-movflags', '+faststart', str(DST)], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-400:]; print(json.dumps(log, indent=1)); print('wrote', DST.name, f'{DST.stat().st_size / 1e6:.2f} MB', '|', WAV.name, f'{WAV.stat().st_size / 1e6:.1f} MB')
