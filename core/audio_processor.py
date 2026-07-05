import subprocess
import os
import librosa
import numpy as np
from pydub import AudioSegment
from utils.logger import logger

class AudioProcessor:
    def __init__(self, config):
        self.config = config
        self.sample_rate = 16000
    
    def extract_audio_from_video(self, video_path, output_path):
        logger.info(f"从视频提取音频: {video_path}")
        
        subprocess.run([
            "ffmpeg", "-i", video_path,
            "-vn", "-acodec", "pcm_s16le",
            "-ar", str(self.sample_rate), "-ac", "1", "-y",
            output_path
        ], check=True, capture_output=True)
        
        logger.info(f"音频提取完成: {output_path}")
        return output_path
    
    def load_audio(self, audio_path):
        y, sr = librosa.load(audio_path, sr=self.sample_rate)
        return y, sr
    
    def load_audio_pydub(self, audio_path):
        return AudioSegment.from_wav(audio_path)
    
    def save_segment(self, audio_segment, start_time, end_time, output_path):
        seg_audio = audio_segment[int(start_time * 1000):int(end_time * 1000)]
        seg_audio.export(output_path, format="wav")
        return output_path
    
    def calculate_energy(self, audio):
        samples = np.array(audio.get_array_of_samples()).astype(np.float32) / 32768.0
        return np.sqrt(np.mean(samples**2))
    
    def is_high_energy(self, audio_segment, threshold=None):
        if threshold is None:
            threshold = self.config.get('vad.energy_threshold', 0.01)
        
        return self.calculate_energy(audio_segment) > threshold