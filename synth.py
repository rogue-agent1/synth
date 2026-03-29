#!/usr/bin/env python3
"""Simple audio synthesizer. Zero dependencies."""
import math, struct, sys

def sine(freq, t): return math.sin(2*math.pi*freq*t)
def square(freq, t): return 1.0 if sine(freq, t) >= 0 else -1.0
def sawtooth(freq, t): return 2.0 * (freq*t - math.floor(freq*t + 0.5))
def triangle(freq, t): return 2.0 * abs(sawtooth(freq, t)) - 1.0

def noise(freq=0, t=0):
    import random
    return random.uniform(-1, 1)

def adsr(t, attack=0.1, decay=0.1, sustain=0.7, release=0.2, duration=1.0):
    if t < attack: return t / attack
    t -= attack
    if t < decay: return 1.0 - (1.0 - sustain) * t / decay
    t -= decay
    sus_time = duration - attack - decay - release
    if t < sus_time: return sustain
    t -= sus_time
    if t < release: return sustain * (1.0 - t / release)
    return 0.0

def render(osc, freq, duration=1.0, sample_rate=44100, envelope=None, amplitude=0.8):
    n = int(sample_rate * duration)
    samples = []
    for i in range(n):
        t = i / sample_rate
        val = osc(freq, t) * amplitude
        if envelope:
            val *= adsr(t, **envelope, duration=duration)
        samples.append(val)
    return samples

def mix(*tracks):
    length = max(len(t) for t in tracks)
    result = [0.0] * length
    for track in tracks:
        for i, s in enumerate(track):
            result[i] += s
    mx = max(abs(s) for s in result) or 1
    return [s / mx for s in result]

def to_wav_bytes(samples, sample_rate=44100):
    data = struct.pack(f"<{len(samples)}h", *[max(-32768, min(32767, int(s*32767))) for s in samples])
    header = b"RIFF" + struct.pack("<I", 36+len(data)) + b"WAVE"
    header += b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate*2, 2, 16)
    header += b"data" + struct.pack("<I", len(data))
    return header + data

if __name__ == "__main__":
    env = {"attack": 0.05, "decay": 0.1, "sustain": 0.6, "release": 0.3}
    s = render(sine, 440, 1.0, envelope=env)
    with open("synth.wav", "wb") as f:
        f.write(to_wav_bytes(s))
    print("Wrote synth.wav")
