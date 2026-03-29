from synth import sine, square, sawtooth, triangle, adsr, render, mix, to_wav_bytes
import math
assert abs(sine(1, 0.25) - 1.0) < 0.01
assert square(1, 0.1) == 1.0
assert square(1, 0.6) == -1.0
assert abs(adsr(0, attack=0.1)) < 0.01
assert abs(adsr(0.1, attack=0.1) - 1.0) < 0.01
s = render(sine, 440, 0.01)
assert len(s) == 441
m = mix(s, s)
assert len(m) == 441
b = to_wav_bytes(s)
assert b[:4] == b"RIFF"
print("Synth tests passed")