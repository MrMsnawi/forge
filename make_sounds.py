import wave
import struct
import math

def generate_tone(filename, frequency, duration, sample_rate=44100):
    num_samples = int(duration * sample_rate)
    with wave.open(filename, 'w') as wav_file:
        nchannels = 1
        sampwidth = 2
        framerate = sample_rate
        comptype = "NONE"
        compname = "not compressed"
        wav_file.setparams((nchannels, sampwidth, framerate, num_samples, comptype, compname))
        
        for i in range(num_samples):
            # Simple sine wave, fade out at the end
            t = float(i) / sample_rate
            fade = 1.0
            if num_samples - i < 2000:
                fade = (num_samples - i) / 2000.0
                
            value = int(32767.0 * math.sin(2.0 * math.pi * frequency * t) * 0.5 * fade)
            data = struct.pack('<h', value)
            wav_file.writeframesraw(data)

def generate_chime(filename, duration, sample_rate=44100):
    num_samples = int(duration * sample_rate)
    with wave.open(filename, 'w') as wav_file:
        nchannels = 1
        sampwidth = 2
        framerate = sample_rate
        comptype = "NONE"
        compname = "not compressed"
        wav_file.setparams((nchannels, sampwidth, framerate, num_samples, comptype, compname))
        
        for i in range(num_samples):
            t = float(i) / sample_rate
            fade = max(0.0, 1.0 - (t / duration)) # Linear fade out
            
            # Complex chime sound
            v1 = math.sin(2.0 * math.pi * 440.0 * t) 
            v2 = math.sin(2.0 * math.pi * 554.37 * t) # C#
            v3 = math.sin(2.0 * math.pi * 659.25 * t) # E
            
            value = int(32767.0 * ((v1 + v2 + v3) / 3.0) * 0.5 * fade)
            data = struct.pack('<h', value)
            wav_file.writeframesraw(data)

def generate_start_tone(filename, duration, sample_rate=44100):
    num_samples = int(duration * sample_rate)
    with wave.open(filename, 'w') as wav_file:
        nchannels = 1
        sampwidth = 2
        framerate = sample_rate
        comptype = "NONE"
        compname = "not compressed"
        wav_file.setparams((nchannels, sampwidth, framerate, num_samples, comptype, compname))
        
        for i in range(num_samples):
            t = float(i) / sample_rate
            fade = 1.0
            if t > duration - 0.1:
                fade = (duration - t) / 0.1 # quick fade out
            
            # Bright, ascending two-note chime
            if t < duration / 2:
                freq = 523.25 # C5
            else:
                freq = 659.25 # E5
                
            value = int(32767.0 * math.sin(2.0 * math.pi * freq * t) * 0.5 * fade)
            data = struct.pack('<h', value)
            wav_file.writeframesraw(data)

if __name__ == '__main__':
    generate_tone("work_done.wav", 800.0, 0.5)
    generate_chime("break_done.wav", 1.5)
    generate_start_tone("work_start.wav", 0.4)
    print("Sounds generated.")
