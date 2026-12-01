"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa, version 2 with piano. Step 1: compose and synthesise the music.   ../../.venv/bin/python -I make_music.py   (numpy and the ffmpeg bundled with imageio-ffmpeg; no network)

An original piece of 26.0 seconds for solo piano, written here as a list of notes and played by an additive synthesiser written here: no sample, no recording and no melody of anyone else's is used, so there is nothing to license or credit.
Time is in beats of one second (60 beats per minute). The piece follows the film: bars of four beats (4 s) on the chords C - Am - F - G - C while the view zooms out (0 to 20 s), then a long C major chord that rings out over the last 6 s (the hold on the whole Earth).
  bass: one low note on the first beat of each bar and the fifth on the third beat;  arpeggio: eight soft eighth notes a bar through the four tones of the chord (up and back);  melody: a few long notes above, in C major pentatonic (E, G, D, C, A, B only on the way, never a note outside the chord's key).
  dynamics: the playing grows from soft (velocity 0.55) to fuller (0.92) over the 20 s of the zoom, then the last chord is played with a short roll and left to ring; a fade-in of 0.3 s and a fade-out over the last 2.3 s.
Synthesis: every note is 12 partials with a slight stretch (inharmonicity), strings in pairs detuned by 0.03 per cent, a decay that is slower for low notes and for the first partials, a hammer thump, a soft pedal tail, notes placed from left (low) to right (high) a little; then a room (a stereo noise impulse response of 2.0 s, damped in the high frequencies) is mixed in.
Loudness: set to -16 LUFS integrated (EBU R128, measured with ffmpeg's ebur128) with the true peak under -1 dB.
Writes outputs/Hargeisa_Zoom_Out_Piano_26s.wav (44.1 kHz, 16 bit, stereo), data/piano_notes.csv (every note: start beat, length, MIDI number, velocity, register) and data/piano_log.json.
"""
import csv, json, math, re, subprocess, wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
SR, SECONDS, BEAT = 44100, 26.0, 1.0
FF = imageio_ffmpeg.get_ffmpeg_exe()
rng = np.random.default_rng(22)

# ---------------------------------------------------------------- the score (MIDI numbers: 60 = middle C)
CHORDS = {'C': dict(bass=(36, 43), tones=[60, 64, 67, 72]), 'Am': dict(bass=(33, 40), tones=[57, 60, 64, 69]), 'F': dict(bass=(41, 48), tones=[57, 60, 65, 69]), 'G': dict(bass=(43, 50), tones=[59, 62, 67, 71])}
BARS = ['C', 'Am', 'F', 'G', 'C']
ARP = [0, 1, 2, 3, 2, 1, 2, 1]                                                       # eighth notes of a bar, as indices into the four tones
MELODY = {0: [(0.0, 1.5, 76), (1.5, 0.5, 79), (2.0, 2.0, 76)], 1: [(0.0, 1.0, 76), (1.0, 1.0, 74), (2.0, 2.0, 72)], 2: [(0.0, 1.5, 72), (1.5, 0.5, 69), (2.0, 2.0, 72)],
          3: [(0.0, 1.0, 74), (1.0, 1.0, 71), (2.0, 2.0, 74)], 4: [(0.0, 1.0, 76), (1.0, 3.0, 79)]}      # (beat in the bar, length, MIDI)
notes = []                                                                           # (start beat, length in beats, midi, velocity, part)
def vel_at(beat): return 0.55 + 0.37 * min(max(beat / 20.0, 0.0), 1.0)
for b, name in enumerate(BARS):
    c = CHORDS[name]; s0 = 4.0 * b
    notes.append((s0, 3.6, c['bass'][0], vel_at(s0) * 0.95, 'bass')); notes.append((s0 + 2.0, 1.9, c['bass'][1], vel_at(s0) * 0.72, 'bass'))
    for k, idx in enumerate(ARP):
        beat = s0 + 0.5 * k; accent = 1.0 if k % 2 == 0 else 0.8; notes.append((beat, 0.9, c['tones'][idx], vel_at(beat) * 0.62 * accent * (1.0 + 0.04 * rng.standard_normal()), 'arpeggio'))
    for (bt, ln, m) in MELODY[b]: notes.append((s0 + bt, ln, m, vel_at(s0 + bt) * 0.92, 'melody'))
# the last 6 seconds: a C major chord rolled from the bottom, then left to ring; a high C like a bell
final = [(20.0, 36), (20.12, 43), (20.24, 52), (20.36, 59), (20.48, 64), (20.60, 67), (20.72, 72)]
for k, (bt, m) in enumerate(final): notes.append((bt, 5.0, m, 0.80 - 0.02 * k, 'final chord'))
notes.append((22.5, 3.0, 84, 0.42, 'final chord'))
notes.sort(key=lambda n: (n[0], n[2]))
assert max(n[0] for n in notes) < SECONDS and len(notes) > 60
# the pitches must stay in the key of C major (no sharps or flats): a check of the score itself
assert all(n[2] % 12 in (0, 2, 4, 5, 7, 9, 11) for n in notes)

# ---------------------------------------------------------------- the piano
def midi_hz(m): return 440.0 * 2 ** ((m - 69) / 12)
NPART = 12
def piano_note(m, dur, vel):
    f = midi_hz(m); tau1 = 7.0 * (f / 65.41) ** -0.55; tail = 1.6; L = dur + tail; n = int(L * SR); t = np.arange(n) / SR
    B = 3.0e-4; out_l = np.zeros(n); out_r = np.zeros(n); pan = min(max((m - 60) / 48.0 * 0.5, -0.5), 0.5)
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.9))                               # the pedal: the note is not damped at once
    for sdet, side in ((-0.0003, 0.0), (0.0003, 1.0)):                                   # a pair of strings, slightly apart
        sig = np.zeros(n)
        for k in range(1, NPART + 1):
            fk = k * f * math.sqrt(1 + B * k * k) * (1 + sdet)
            if fk > 14000: break
            a = k ** -1.1 * (0.45 + 0.55 * abs(math.sin(math.pi * k * 0.12))) * vel ** (0.3 * (k - 1))
            sig += a * np.exp(-t / (tau1 / (1 + 0.55 * (k - 1)))) * np.sin(2 * math.pi * fk * t + rng.uniform(0, 2 * math.pi))
        sig *= rel * np.minimum(t / 0.002, 1.0)
        g_l, g_r = (0.5 + (0.12 if side == 0 else -0.12)), (0.5 - (0.12 if side == 0 else -0.12))
        out_l += sig * g_l * (1 - pan); out_r += sig * g_r * (1 + pan)
    k_h = int(0.012 * SR); thump = rng.standard_normal(k_h) * np.exp(-np.arange(k_h) / (0.003 * SR)); thump = np.convolve(thump, np.ones(8) / 8, mode='same')
    out_l[:k_h] += 0.05 * vel * thump; out_r[:k_h] += 0.05 * vel * thump
    return np.column_stack([out_l, out_r]) * vel ** 0.7

N = int(SECONDS * SR); dry = np.zeros((N, 2))
for (bt, ln, m, v, part) in notes:
    s = int(round(bt * BEAT * SR)); y = piano_note(m, ln * BEAT, float(np.clip(v, 0.2, 1.0))); e = min(s + len(y), N); dry[s:e] += y[:e - s]
# the room
irn = int(2.0 * SR); ti = np.arange(irn) / SR; ir = np.zeros((irn, 2))
for ch in range(2):
    nz = rng.standard_normal(irn); spec = np.fft.rfft(nz); fr = np.fft.rfftfreq(irn, 1 / SR); spec *= 1.0 / (1.0 + (fr / 5000.0) ** 2); nz = np.fft.irfft(spec, irn)
    ir[:, ch] = nz * np.exp(-ti * 6.9 / 1.6) * np.minimum(ti / 0.015, 1.0)
ir /= np.sqrt((ir ** 2).sum(axis=0).max())
nfft = 1 << int(math.ceil(math.log2(N + irn))); wet = np.column_stack([np.fft.irfft(np.fft.rfft(dry[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[:N] for c in range(2)])
mix = 0.85 * dry + 0.30 * wet * (np.abs(dry).max() / max(np.abs(wet).max(), 1e-9)) * 0.5
t = np.arange(N) / SR; fade = np.minimum(t / 0.3, 1.0) * np.where(t > SECONDS - 2.3, 0.5 + 0.5 * np.cos(math.pi * np.clip((t - (SECONDS - 2.3)) / 2.3, 0, 1)), 1.0); mix *= fade[:, None]

# ---------------------------------------------------------------- loudness: -16 LUFS integrated, true peak under -1 dB
def write_wav(path, x):
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
def measure(path):
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = r[r.rindex('Summary:'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)[1])
OUT.mkdir(exist_ok=True); WAV = OUT / 'Hargeisa_Zoom_Out_Piano_26s.wav'
x = mix / np.abs(mix).max() * 0.5; write_wav(WAV, x); i0, p0 = measure(WAV)
x = x * 10 ** ((-16.0 - i0) / 20)
if 20 * math.log10(np.abs(x).max()) > -1.5: x = np.tanh(x * 1.0) / np.tanh(1.0) * 0.0 + x                      # (no limiter is needed for this piece; the check below stops if one is)
write_wav(WAV, x); i1, p1 = measure(WAV); assert abs(i1 + 16.0) < 0.5 and p1 <= -1.0, (i1, p1)

# ---------------------------------------------------------------- tables
DATA.mkdir(exist_ok=True)
reg = lambda m: 'low' if m < 48 else 'middle' if m < 72 else 'high'
with open(DATA / 'piano_notes.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['start_s', 'length_s', 'midi', 'frequency_hz', 'velocity', 'part', 'register'])
    for (bt, ln, m, v, part) in notes: w.writerow([round(bt * BEAT, 3), round(ln * BEAT, 3), m, round(midi_hz(m), 3), round(float(np.clip(v, 0.2, 1.0)), 3), part, reg(m)])
log = {'seconds': SECONDS, 'sample_rate': SR, 'notes': len(notes), 'chords': BARS, 'tempo_bpm': 60, 'integrated_loudness_lufs': i1, 'sample_peak_dbfs': p1, 'loudness_before_gain_lufs': i0, 'gain_db': round(-16.0 - i0, 3), 'key': 'C major (no sharps or flats)',
       'method': 'original score and additive synthesis written in make_music.py; no sample, no recording', 'seed': 22}
(DATA / 'piano_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1))
