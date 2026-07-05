import torch
import numpy as np
from silero_vad import load_silero_vad, get_speech_timestamps
from utils.logger import logger

class VADEngine:
    def __init__(self, config):
        self.config = config.get_vad_config()
        self.model = None
        self.sample_rate = 16000
    
    def load_model(self):
        logger.info("加载Silero VAD模型...")
        self.model = load_silero_vad(onnx=True)
        logger.info("VAD模型加载完成")
    
    def detect_speech(self, audio_data):
        if self.model is None:
            self.load_model()
        
        y_tensor = torch.from_numpy(audio_data).float()
        
        speech_segments = get_speech_timestamps(
            y_tensor,
            self.model,
            sampling_rate=self.sample_rate,
            min_speech_duration_ms=int(self.config.get('min_speech_duration', 0.3) * 1000),
            min_silence_duration_ms=int(self.config.get('min_silence_duration', 0.5) * 1000),
            speech_pad_ms=0
        )
        
        segments = [(seg['start'] / self.sample_rate, seg['end'] / self.sample_rate) 
                    for seg in speech_segments]
        
        logger.info(f"VAD检测到 {len(segments)} 个语音段")
        return segments
    
    def filter_segments(self, segments, audio_pydub, audio_processor):
        min_duration = self.config.get('min_segment_duration', 0.3)
        
        filtered = []
        for start, end in segments:
            if (end - start) < min_duration:
                continue
            
            seg_audio = audio_pydub[int(start * 1000):int(end * 1000)]
            if audio_processor.is_high_energy(seg_audio):
                filtered.append((start, end))
        
        logger.info(f"过滤后剩余 {len(filtered)} 个有效语音段")
        return filtered