#!/usr/bin/env python3
"""synth - Software synthesizer with oscillators, envelopes, and effects."""
import sys, math, struct

def sine(freq, duration, sr=44100, amp=0.5):
    return [amp * math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def square(freq, duration, sr=44100, amp=0.5):
    return [amp * (1 if math.sin(2 * math.pi * freq * t / sr) >= 0 else -1) for t in range(int(sr * duration))]

def sawtooth(freq, duration, sr=44100, amp=0.5):
    return [amp * (2 * (freq * t / sr - math.floor(freq * t / sr + 0.5))) for t in range(int(sr * duration))]

def triangle(freq, duration, sr=44100, amp=0.5):
    return [amp * (4 * abs(freq * t / sr - math.floor(freq * t / sr + 0.5)) - 1) for t in range(int(sr * duration))]

def adsr(samples, attack, decay, sustain, release, sr=44100):
    a, d, r_ = int(attack * sr), int(decay * sr), int(release * sr)
    n = len(samples)
    result = []
    for i, s in enumerate(samples):
        if i < a:
            env = i / a if a > 0 else 1
        elif i < a + d:
            env = 1 - (1 - sustain) * (i - a) / d if d > 0 else sustain
        elif i < n - r_:
            env = sustain
        else:
            remaining = n - i
            env = sustain * remaining / r_ if r_ > 0 else 0
        result.append(s * env)
    return result

def mix(tracks):
    length = max(len(t) for t in tracks)
    result = [0.0] * length
    for t in tracks:
        for i, s in enumerate(t):
            result[i] += s
    mx = max(abs(s) for s in result) or 1
    return [s / mx for s in result]

def to_wav_bytes(samples, sr=44100):
    data = b"".join(struct.pack("<h", max(-32768, min(32767, int(s * 32767)))) for s in samples)
    header = struct.pack("<4sI4s", b"RIFF", 36 + len(data), b"WAVE")
    fmt = struct.pack("<4sIHHIIHH", b"fmt ", 16, 1, 1, sr, sr * 2, 2, 16)
    return header + fmt + struct.pack("<4sI", b"data", len(data)) + data

def test():
    s = sine(440, 0.01)
    assert len(s) == 441
    assert abs(s[0]) < 0.01
    sq = square(440, 0.01)
    assert all(abs(abs(x) - 0.5) < 0.01 for x in sq)
    sw = sawtooth(440, 0.01)
    assert len(sw) == 441
    tri = triangle(440, 0.01)
    assert len(tri) == 441
    env = adsr(sine(440, 0.1), 0.02, 0.02, 0.7, 0.02)
    assert len(env) == len(sine(440, 0.1))
    assert abs(env[0]) < 0.01
    mixed = mix([sine(440, 0.01), sine(880, 0.01)])
    assert len(mixed) == 441
    assert all(-1 <= s <= 1 for s in mixed)
    wav = to_wav_bytes(sine(440, 0.01))
    assert wav[:4] == b"RIFF"
    assert wav[8:12] == b"WAVE"
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("synth: Software synthesizer. Use --test")
