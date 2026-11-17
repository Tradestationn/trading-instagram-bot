"""
Generates a soothing 30-second ambient lo-fi chord-progression WAV file.
Uses only the standard library (wave, struct, math). Original, royalty-free.

    python make_audio.py            # writes assets/trading_beat.wav
    from make_audio import generate; generate("some/path.wav")
"""

import math
import os
import struct
import wave

SAMPLE_RATE = 44100
DURATION = 30.0  # seconds

# Fmaj7 - Em7 - Dm7 - Cmaj7
CHORDS = [
    [174.61, 220.00, 261.63, 329.63],
    [164.81, 196.00, 246.94, 293.66],
    [146.83, 174.61, 220.00, 261.63],
    [130.81, 164.81, 196.00, 246.94],
]


def generate(output_path="assets/trading_beat.wav"):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    num_samples = int(SAMPLE_RATE * DURATION)
    chord_duration = DURATION / len(CHORDS)
    two_pi = 2 * math.pi

    frames = bytearray()
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        chord = CHORDS[min(int(t / chord_duration), len(CHORDS) - 1)]
        lfo = 0.7 + 0.3 * math.sin(two_pi * 0.2 * t)
        env = math.sin(math.pi * ((t % chord_duration) / chord_duration))

        left = right = 0.0
        for f_idx, freq in enumerate(chord):
            v = math.sin(two_pi * freq * t) + 0.3 * math.sin(two_pi * freq * 2 * t)
            left += v * env * lfo * 0.2
            right += v * env * lfo * 0.2 * (0.9 if f_idx % 2 == 0 else 1.1)

        crackle = 0.005 * math.sin(two_pi * 3200 * t) * (1 if (i % 700 < 50) else 0)
        left += crackle
        right += crackle

        frames += struct.pack("<hh",
                              max(-32767, min(32767, int(left * 32767))),
                              max(-32767, min(32767, int(right * 32767))))

    with wave.open(output_path, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))

    print(f"Generated {DURATION:.0f}-second ambient audio track: {output_path}")
    return output_path


if __name__ == "__main__":
    generate()
