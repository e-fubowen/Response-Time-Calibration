import librosa
import numpy as np
from sklearn.cluster import DBSCAN
from scipy.spatial.distance import cosine
from utils.logger import logger

class AutoVoiceClassifier:
    def __init__(self, config):
        self.config = config.get_classification_config()
        self.clustering = DBSCAN(
            eps=self.config.get('eps', 0.3),
            min_samples=self.config.get('min_samples', 3)
        )
        self.voice_types = {}
        self.templates = {}
    
    def extract_features(self, audio_path, sr=16000):
        try:
            y, _ = librosa.load(audio_path, sr=sr)
            if len(y) == 0:
                return None
            
            features = []
            
            # MFCC特征
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_mean = np.mean(mfcc, axis=1)
            mfcc_std = np.std(mfcc, axis=1)
            features.extend(mfcc_mean)
            features.extend(mfcc_std)
            
            # 声音稳定性特征
            stability = self.calculate_stability(y)
            features.append(stability)
            
            # 音高特征
            pitch_feats = self.extract_pitch_features(y, sr)
            features.extend(pitch_feats)
            
            # 频谱特征
            spectral_feats = self.extract_spectral_features(y, sr)
            features.extend(spectral_feats)
            
            return np.array(features)
        except Exception as e:
            logger.warning(f"特征提取失败: {audio_path}, 错误: {e}")
            return None
    
    def calculate_stability(self, audio):
        frame_length = 1024
        hop_length = 512
        
        mfcc = librosa.feature.mfcc(y=audio, sr=16000, n_mfcc=13, 
                                    hop_length=hop_length, n_fft=frame_length)
        stability = np.std(mfcc, axis=0).mean()
        return stability
    
    def extract_pitch_features(self, audio, sr):
        try:
            pitches, magnitudes = librosa.piptrack(y=audio, sr=sr, threshold=0.1)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if len(pitch_values) == 0:
                return [0.0, 0.0]
            
            pitch_mean = np.mean(pitch_values)
            pitch_std = np.std(pitch_values)
            return [pitch_mean, pitch_std]
        except:
            return [0.0, 0.0]
    
    def extract_spectral_features(self, audio, sr):
        try:
            spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr)
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio, sr=sr)
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
            
            return [
                np.mean(spectral_centroid),
                np.std(spectral_centroid),
                np.mean(spectral_bandwidth),
                np.mean(spectral_rolloff)
            ]
        except:
            return [0.0, 0.0, 0.0, 0.0]
    
    def classify_all_segments(self, segments_info):
        logger.info("开始自动分类语音段...")
        
        valid_segments = []
        features = []
        
        for seg_info in segments_info:
            feat = self.extract_features(seg_info['path'])
            if feat is not None:
                features.append(feat)
                valid_segments.append(seg_info)
        
        if len(features) == 0:
            logger.warning("没有提取到有效特征")
            return segments_info
        
        features_array = np.array(features)
        
        # 特征归一化
        logger.info("特征归一化...")
        feature_mean = np.mean(features_array, axis=0)
        feature_std = np.std(features_array, axis=0)
        feature_std[feature_std == 0] = 1  # 避免除零
        normalized_features = (features_array - feature_mean) / feature_std
        
        # 聚类分析（动态调整eps）
        logger.info(f"开始聚类分析，样本数: {len(normalized_features)}, 特征维度: {normalized_features.shape[1]}")
        
        # 尝试不同的eps值
        best_eps = self.config.get('eps', 0.3)
        best_labels = None
        best_n_clusters = 0
        
        for eps in [0.1, 0.3, 0.5, 0.8, 1.0]:
            test_clustering = DBSCAN(eps=eps, min_samples=self.config.get('min_samples', 3))
            test_labels = test_clustering.fit_predict(normalized_features)
            n_clusters = len(set(test_labels)) - (1 if -1 in test_labels else 0)
            
            logger.info(f"eps={eps}: 识别出 {n_clusters} 个类别, 噪音点: {sum(test_labels == -1)}")
            
            if n_clusters > 0 and n_clusters <= 5:  # 合理的类别数
                best_eps = eps
                best_labels = test_labels
                best_n_clusters = n_clusters
                break
        
        if best_labels is None:
            # 使用默认值
            best_labels = self.clustering.fit_predict(normalized_features)
            best_n_clusters = len(set(best_labels)) - (1 if -1 in best_labels else 0)
        
        logger.info(f"最终选择 eps={best_eps}, 识别出 {best_n_clusters} 个声音类别")
        
        # 识别声音类型
        self.identify_voice_types(best_labels, normalized_features, valid_segments)
        
        # 应用分类
        classified = []
        for seg_info, label in zip(valid_segments, best_labels):
            voice_type = self.voice_types.get(label, 'unclassified')
            seg_info['type'] = voice_type
            seg_info['cluster_label'] = label
            classified.append(seg_info)
            
            # 保存模板
            if voice_type in ['user', 'tts']:
                mask = (best_labels == label)
                self.save_template(voice_type, normalized_features[mask])
        
        logger.info(f"分类统计: 用户={sum(1 for s in classified if s['type']=='user')}, "
                   f"TTS={sum(1 for s in classified if s['type']=='tts')}, "
                   f"噪音={sum(1 for s in classified if s['type']=='noise')}")
        
        return classified
    
    def identify_voice_types(self, labels, features, segments_info):
        cluster_stats = {}
        
        for label in set(labels):
            if label == -1:
                self.voice_types[label] = 'noise'
                continue
            
            mask = (labels == label)
            cluster_features = features[mask]
            cluster_segments = [s for s, m in zip(segments_info, mask) if m]
            
            # 计算特征统计
            stability_score = np.std(cluster_features, axis=0).mean()
            durations = [s['end'] - s['start'] for s in cluster_segments]
            duration_std = np.std(durations) if len(durations) > 1 else 0
            
            cluster_stats[label] = {
                'stability': stability_score,
                'duration_std': duration_std,
                'count': len(cluster_segments),
                'mean_duration': np.mean(durations),
                'durations': durations
            }
            
            logger.info(f"聚类 {label}: 样本数={len(cluster_segments)}, "
                       f"稳定性={stability_score:.4f}, "
                       f"时长标准差={duration_std:.4f}, "
                       f"平均时长={np.mean(durations):.2f}s")
        
        # 智能识别用户和TTS
        stability_threshold = self.config.get('tts_stability_threshold', 0.15)
        duration_std_threshold = self.config.get('duration_std_threshold', 0.5)
        
        # 找出最稳定的聚类作为TTS候选
        tts_candidates = []
        for label, stats in cluster_stats.items():
            if stats['stability'] < stability_threshold and stats['duration_std'] < duration_std_threshold:
                tts_candidates.append((label, stats))
        
        # 选择稳定性最高的作为TTS
        if tts_candidates:
            tts_label = min(tts_candidates, key=lambda x: x[1]['stability'])[0]
            self.voice_types[tts_label] = 'tts'
            logger.info(f"✓ 识别聚类 {tts_label} 为TTS (稳定性: {cluster_stats[tts_label]['stability']:.4f})")
        
        # 其他聚类归为用户
        for label in cluster_stats:
            if label not in self.voice_types:
                self.voice_types[label] = 'user'
                logger.info(f"✓ 识别聚类 {label} 为用户 (稳定性: {cluster_stats[label]['stability']:.4f})")
    
    def save_template(self, voice_type, features):
        if voice_type not in self.templates:
            self.templates[voice_type] = {
                'centroid': np.mean(features, axis=0),
                'count': len(features)
            }
        else:
            old_count = self.templates[voice_type]['count']
            old_centroid = self.templates[voice_type]['centroid']
            new_centroid = (old_centroid * old_count + np.mean(features, axis=0) * len(features)) / (old_count + len(features))
            self.templates[voice_type] = {
                'centroid': new_centroid,
                'count': old_count + len(features)
            }
    
    def classify_single_segment(self, features):
        if not self.templates:
            return 'unclassified', 0.0
        
        scores = {}
        for voice_type, template in self.templates.items():
            centroid = template['centroid']
            sim = 1 - cosine(features, centroid)
            scores[voice_type] = sim
        
        if not scores:
            return 'unclassified', 0.0
        
        best_type = max(scores, key=scores.get)
        confidence = scores[best_type]
        
        if confidence < 0.6:
            return 'unclassified', confidence
        
        return best_type, confidence