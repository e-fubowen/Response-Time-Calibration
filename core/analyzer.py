import os
import librosa
import pandas as pd
from datetime import datetime

from core.audio_processor import AudioProcessor
from core.vad_engine import VADEngine
from core.auto_classifier import AutoVoiceClassifier
from core.onset_detector import HighPrecisionOnsetDetector
from core.interaction_pairer import InteractionPairer
from core.asr_engine import ASREngine
from utils.config_loader import ConfigLoader
from utils.logger import logger

class VoiceResponseAnalyzer:
    def __init__(self, config_path=None):
        self.config = ConfigLoader(config_path)
        self.output_config = self.config.get_output_config()
        
        # 初始化核心模块
        self.audio_processor = AudioProcessor(self.config)
        self.vad_engine = VADEngine(self.config)
        self.classifier = AutoVoiceClassifier(self.config)
        self.onset_detector = HighPrecisionOnsetDetector(self.config)
        self.pairer = InteractionPairer(self.config)
        self.asr_engine = ASREngine(self.config)
        
        # 创建输出目录
        self.segments_dir = self.output_config.get('segments_dir', 'segments_auto')
        os.makedirs(self.segments_dir, exist_ok=True)
    
    def analyze_video(self, video_path, output_csv=None):
        logger.info("="*60)
        logger.info(f"开始分析视频: {video_path}")
        logger.info("="*60)
        
        # 1. 提取音频
        audio_path = os.path.join(os.path.dirname(video_path), 'temp_audio.wav')
        audio_path = self.audio_processor.extract_audio_from_video(video_path, audio_path)
        
        # 2. 加载音频
        audio_data, sr = self.audio_processor.load_audio(audio_path)
        audio_pydub = self.audio_processor.load_audio_pydub(audio_path)
        
        # 3. VAD切分
        raw_segments = self.vad_engine.detect_speech(audio_data)
        filtered_segments = self.vad_engine.filter_segments(raw_segments, audio_pydub, self.audio_processor)
        
        # 4. 保存语音段并收集信息
        segments_info = []
        for i, (start, end) in enumerate(filtered_segments):
            seg_filename = f"seg_{i+1:04d}_{start:.2f}s-{end:.2f}s.wav"
            seg_path = os.path.join(self.segments_dir, seg_filename)
            
            self.audio_processor.save_segment(audio_pydub, start, end, seg_path)
            
            segments_info.append({
                'id': i,
                'path': seg_path,
                'start': start,
                'end': end,
                'duration': end - start
            })
        
        logger.info(f"保存 {len(segments_info)} 个语音段到 {self.segments_dir}")
        
        # 5. 自动分类
        classified_segments = self.classifier.classify_all_segments(segments_info)
        
        # 6. 高精度onset检测
        logger.info("开始高精度onset检测...")
        for seg in classified_segments:
            onset_offset = self.onset_detector.detect_onset(seg['path'])
            offset_time = self.onset_detector.detect_offset(seg['path'])
            
            seg['onset_offset'] = onset_offset
            seg['onset_time'] = seg['start'] + onset_offset
            seg['end_time'] = seg['start'] + offset_time
            seg['real_duration'] = seg['end_time'] - seg['onset_time']
        
        logger.info("Onset检测完成")
        
        # 7. ASR转写
        logger.info("开始ASR转写...")
        valid_segments = [s for s in classified_segments if s['type'] in ['user', 'tts']]
        
        for seg in valid_segments:
            seg['text'] = self.asr_engine.transcribe(seg['path'])
            logger.debug(f"段{seg['id']}: {seg['type']} - '{seg['text'][:30]}'")
        
        logger.info(f"转写完成，共处理 {len(valid_segments)} 个有效段")
        
        # 8. 智能配对
        pairs = self.pairer.pair_interactions(classified_segments)
        
        # 9. 生成结果
        results = self.format_results(pairs)
        
        # 10. 保存结果
        if output_csv is None:
            output_csv = self.output_config.get('csv_filename', 'response_times_auto.csv')
        
        results.to_csv(output_csv, index=False, encoding='utf-8-sig')
        logger.info(f"结果已保存: {output_csv}")
        
        # 11. 生成统计报告
        self.generate_statistics(results)
        
        # 清理临时文件
        if os.path.exists(audio_path):
            os.remove(audio_path)
            logger.info("清理临时文件")
        
        logger.info("="*60)
        logger.info("分析完成！")
        logger.info("="*60)
        
        return results
    
    def format_results(self, pairs):
        records = []
        precision_display = self.output_config.get('precision_display', 2)
        
        for pair in pairs:
            user_seg = pair['user_seg']
            tts_seg = pair['tts_seg']
            
            query_start = user_seg.get('onset_time', user_seg['start'])
            query_end = query_start + user_seg.get('real_duration', user_seg['duration'])
            reply_start = tts_seg.get('onset_time', tts_seg['start'])
            reply_end = reply_start + tts_seg.get('real_duration', tts_seg['duration'])
            
            response_type = "唤醒响应" if pair['type'] == 'wakeup' else "查询响应"
            
            record = {
                'session_id': pair['round'] + 1,
                'type': response_type,
                'query_text': pair['user_text'],
                'reply_text': pair['tts_text'],
                'query_start': round(query_start, 3),
                'query_end': round(query_end, 3),
                'reply_start': round(reply_start, 3),
                'reply_end': round(reply_end, 3),
                'response_time_ms': round(pair['response_time'] * 1000, precision_display),
                'precision': '±10ms'
            }
            
            records.append(record)
        
        df = pd.DataFrame(records)
        
        # 添加顺序号
        df['sequence'] = range(1, len(df) + 1)
        
        # 重新排列列顺序
        columns = ['sequence', 'session_id', 'type', 'query_text', 'reply_text', 
                  'response_time_ms', 'precision', 'query_start', 'query_end', 
                  'reply_start', 'reply_end']
        df = df[columns]
        
        return df
    
    def generate_statistics(self, results_df):
        if results_df.empty:
            logger.warning("没有生成结果，跳过统计")
            return
        
        logger.info("="*60)
        logger.info("统计报告")
        logger.info("="*60)
        
        # 总体统计
        total_interactions = len(results_df)
        wakeup_count = len(results_df[results_df['type'] == '唤醒响应'])
        query_count = len(results_df[results_df['type'] == '查询响应'])
        
        logger.info(f"总交互数: {total_interactions}")
        logger.info(f"唤醒响应: {wakeup_count}")
        logger.info(f"查询响应: {query_count}")
        
        # 唤醒响应时间统计
        wakeup_df = results_df[results_df['type'] == '唤醒响应']
        if not wakeup_df.empty:
            wakeup_times = wakeup_df['response_time_ms'].dropna()
            logger.info(f"唤醒响应时间:")
            logger.info(f"  平均: {wakeup_times.mean():.1f}ms")
            logger.info(f"  中位数: {wakeup_times.median():.1f}ms")
            logger.info(f"  最小: {wakeup_times.min():.1f}ms")
            logger.info(f"  最大: {wakeup_times.max():.1f}ms")
        
        # 查询响应时间统计
        query_df = results_df[results_df['type'] == '查询响应']
        if not query_df.empty:
            query_times = query_df['response_time_ms'].dropna()
            logger.info(f"查询响应时间:")
            logger.info(f"  平均: {query_times.mean():.1f}ms")
            logger.info(f"  中位数: {query_times.median():.1f}ms")
            logger.info(f"  最小: {query_times.min():.1f}ms")
            logger.info(f"  最大: {query_times.max():.1f}ms")
        
        # 会话统计
        sessions = results_df['session_id'].nunique()
        logger.info(f"识别会话数: {sessions}")
        
        logger.info("="*60)