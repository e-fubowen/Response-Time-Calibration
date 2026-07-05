import librosa
import numpy as np
from utils.logger import logger

class EnergyOnsetDetector:
    def detect(self, audio, sr=16000):
        try:
            onset_frames = librosa.onset.onset_detect(
                y=audio, sr=sr, units='time', 
                backtrack=True, wait=1
            )
            if len(onset_frames) > 0:
                return float(onset_frames[0])
        except Exception as e:
            logger.debug(f"能量onset检测失败: {e}")
        return None

class PhaseOnsetDetector:
    def detect(self, audio, sr=16000):
        try:
            onset_frames = librosa.onset.onset_detect(
                y=audio, sr=sr, units='time',
                backtrack=True, wait=1,
                pre_max=1, post_max=1
            )
            if len(onset_frames) > 0:
                return float(onset_frames[0])
        except Exception as e:
            logger.debug(f"相位onset检测失败: {e}")
        return None

class SpectralOnsetDetector:
    def detect(self, audio, sr=16000):
        try:
            D = librosa.stft(audio)
            magnitude = np.abs(D)
            onset_frames = librosa.onset.onset_detect(
                sr=sr, S=magnitude, units='time',
                backtrack=True, wait=1
            )
            if len(onset_frames) > 0:
                return float(onset_frames[0])
        except Exception as e:
            logger.debug(f"频谱onset检测失败: {e}")
        return None

class ComplexDomainOnsetDetector:
    def detect(self, audio, sr=16000):
        try:
            onset_frames = librosa.onset.onset_detect(
                y=audio, sr=sr, units='time',
                backtrack=True, wait=1,
                delta=0.1
            )
            if len(onset_frames) > 0:
                return float(onset_frames[0])
        except Exception as e:
            logger.debug(f"复域onset检测失败: {e}")
        return None

class HighPrecisionOnsetDetector:
    def __init__(self, config):
        self.config = config.get_onset_config()
        self.sample_rate = self.config.get('sample_rate', 16000)
        
        methods_config = self.config.get('methods', ['energy', 'phase', 'spectral', 'complex'])
        self.methods = {}
        
        if 'energy' in methods_config:
            self.methods['energy'] = EnergyOnsetDetector()
        if 'phase' in methods_config:
            self.methods['phase'] = PhaseOnsetDetector()
        if 'spectral' in methods_config:
            self.methods['spectral'] = SpectralOnsetDetector()
        if 'complex' in methods_config:
            self.methods['complex'] = ComplexDomainOnsetDetector()
        
        self.weights = {
            'energy': 0.3,
            'phase': 0.2,
            'spectral': 0.2,
            'complex': 0.3
        }
    
    def detect_onset(self, audio_path):
        try:
            audio, sr = librosa.load(audio_path, sr=self.sample_rate)
            if len(audio) == 0:
                return 0.0
            
            onsets = []
            for name, detector in self.methods.items():
                onset = detector.detect(audio, sr)
                if onset is not None:
                    onsets.append((name, onset))
            
            if not onsets:
                return 0.0
            
            # 加权融合
            total_weight = 0
            weighted_sum = 0
            for name, onset in onsets:
                weight = self.weights.get(name, 0.25)
                weighted_sum += onset * weight
                total_weight += weight
            
            coarse_onset = weighted_sum / total_weight if total_weight > 0 else onsets[0][1]
            
            # 亚像素优化
            if self.config.get('enable_subpixel_refinement', True):
                precise_onset = self.subpixel_refinement(audio, coarse_onset)
            else:
                precise_onset = coarse_onset
            
            return precise_onset
            
        except Exception as e:
            logger.warning(f"Onset检测失败: {audio_path}, 错误: {e}")
            return 0.0
    
    def subpixel_refinement(self, audio, coarse_onset):
        coarse_sample = int(coarse_onset * self.sample_rate)
        window = 20
        
        if coarse_sample < window or coarse_sample >= len(audio) - window:
            return coarse_onset
        
        # 提取局部区域
        local_region = audio[coarse_sample-window:coarse_sample+window]
        
        # 使用抛物线插值
        abs_region = np.abs(local_region)
        peak_idx = np.argmax(abs_region)
        
        if peak_idx == 0 or peak_idx == len(abs_region) - 1:
            return coarse_onset
        
        # 抛物线插值
        y1, y2, y3 = abs_region[peak_idx-1], abs_region[peak_idx], abs_region[peak_idx+1]
        
        if y2 <= y1 or y2 <= y3:
            return coarse_onset
        
        delta = 0.5 * (y1 - y3) / (y1 - 2*y2 + y3)
        fine_sample = coarse_sample - window + peak_idx + delta
        
        fine_onset = fine_sample / self.sample_rate
        
        return max(0.0, fine_onset)
    
    def detect_offset(self, audio_path):
        try:
            audio, sr = librosa.load(audio_path, sr=self.sample_rate)
            if len(audio) == 0:
                return 0.0
            
            frame_length = int(sr * 0.02)
            hop_length = frame_length // 2
            
            energy = librosa.feature.rms(y=audio, frame_length=frame_length, hop_length=hop_length)[0]
            threshold = np.max(energy) * 0.05
            speech_frames = np.where(energy > threshold)[0]
            
            if len(speech_frames) == 0:
                return 0.0
            
            last_frame = speech_frames[-1]
            offset = librosa.frames_to_time(last_frame, sr=sr, hop_length=hop_length)
            
            return offset
        except Exception as e:
            logger.debug(f"Offset检测失败: {audio_path}, 错误: {e}")
            return 0.0