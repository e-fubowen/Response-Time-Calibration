import os
import sys
import librosa
import pandas as pd

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.audio_processor import AudioProcessor
from core.vad_engine import VADEngine
from core.auto_classifier import AutoVoiceClassifier
from core.onset_detector import HighPrecisionOnsetDetector
from core.interaction_pairer import InteractionPairer
from core.asr_engine import ASREngine
from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader
from utils.logger import logger

def test_audio_analysis(audio_path):
    """直接分析音频文件的测试函数"""
    logger.info("="*60)
    logger.info(f"开始分析音频: {audio_path}")
    logger.info("="*60)
    
    try:
        # 初始化组件
        config = ConfigLoader()
        audio_processor = AudioProcessor(config)
        vad_engine = VADEngine(config)
        classifier = AutoVoiceClassifier(config)
        onset_detector = HighPrecisionOnsetDetector(config)
        pairer = InteractionPairer(config)
        asr_engine = ASREngine(config)
        
        # 加载音频
        audio_data, sr = audio_processor.load_audio(audio_path)
        audio_pydub = audio_processor.load_audio_pydub(audio_path)
        
        # VAD切分
        raw_segments = vad_engine.detect_speech(audio_data)
        filtered_segments = vad_engine.filter_segments(raw_segments, audio_pydub, audio_processor)
        
        # 保存语音段
        segments_dir = "segments_auto_test"
        os.makedirs(segments_dir, exist_ok=True)
        
        segments_info = []
        for i, (start, end) in enumerate(filtered_segments):
            seg_filename = f"seg_{i+1:04d}_{start:.2f}s-{end:.2f}s.wav"
            seg_path = os.path.join(segments_dir, seg_filename)
            
            audio_processor.save_segment(audio_pydub, start, end, seg_path)
            
            segments_info.append({
                'id': i,
                'path': seg_path,
                'start': start,
                'end': end,
                'duration': end - start
            })
        
        logger.info(f"保存 {len(segments_info)} 个语音段")
        
        # 自动分类
        classified_segments = classifier.classify_all_segments(segments_info)
        
        # 高精度onset检测
        logger.info("开始高精度onset检测...")
        for seg in classified_segments:
            onset_offset = onset_detector.detect_onset(seg['path'])
            offset_time = onset_detector.detect_offset(seg['path'])
            
            seg['onset_offset'] = onset_offset
            seg['onset_time'] = seg['start'] + onset_offset
            seg['end_time'] = seg['start'] + offset_time
            seg['real_duration'] = seg['end_time'] - seg['onset_time']
        
        logger.info("Onset检测完成")
        
        # ASR转写（只转写前10个用于测试）
        logger.info("开始ASR转写（测试模式，只转写前10个）...")
        valid_segments = [s for s in classified_segments if s['type'] in ['user', 'tts']]
        test_segments = valid_segments[:10]  # 只测试前10个
        
        for seg in test_segments:
            seg['text'] = asr_engine.transcribe(seg['path'])
            logger.info(f"段{seg['id']}: {seg['type']} - '{seg['text'][:50]}'")
        
        # 智能配对
        pairs = pairer.pair_interactions(classified_segments)
        
        # 生成结果
        records = []
        for pair in pairs:
            user_seg = pair['user_seg']
            tts_seg = pair['tts_seg']
            
            query_start = user_seg.get('onset_time', user_seg['start'])
            query_end = query_start + user_seg.get('real_duration', user_seg['duration'])
            reply_start = tts_seg.get('onset_time', tts_seg['start'])
            reply_end = reply_start + tts_seg.get('real_duration', tts_seg['duration'])
            
            response_type = "唤醒响应" if pair['type'] == 'wakeup' else "查询响应"
            
            record = {
                'sequence': len(records) + 1,
                'session_id': pair['round'] + 1,
                'type': response_type,
                'query_text': pair['user_text'],
                'reply_text': pair['tts_text'],
                'query_start': round(query_start, 3),
                'query_end': round(query_end, 3),
                'reply_start': round(reply_start, 3),
                'reply_end': round(reply_end, 3),
                'response_time_ms': round(pair['response_time'] * 1000, 2),
                'precision': '±10ms'
            }
            
            records.append(record)
        
        results_df = pd.DataFrame(records)
        
        # 保存结果
        output_csv = "response_times_test.csv"
        results_df.to_csv(output_csv, index=False, encoding='utf-8-sig')
        logger.info(f"结果已保存: {output_csv}")
        
        # 显示结果
        if not results_df.empty:
            logger.info("\n" + "="*60)
            logger.info("分析结果预览")
            logger.info("="*60)
            print(results_df.to_string(index=False))
            logger.info("="*60)
        else:
            logger.warning("没有检测到有效的交互")
        
        # 统计报告
        if not results_df.empty:
            logger.info("\n" + "="*60)
            logger.info("统计报告")
            logger.info("="*60)
            logger.info(f"总交互数: {len(results_df)}")
            logger.info(f"唤醒响应: {len(results_df[results_df['type'] == '唤醒响应'])}")
            logger.info(f"查询响应: {len(results_df[results_df['type'] == '查询响应'])}")
            
            wakeup_df = results_df[results_df['type'] == '唤醒响应']
            if not wakeup_df.empty:
                logger.info(f"唤醒响应时间: 平均{wakeup_df['response_time_ms'].mean():.1f}ms, "
                           f"中位数{wakeup_df['response_time_ms'].median():.1f}ms")
            
            query_df = results_df[results_df['type'] == '查询响应']
            if not query_df.empty:
                logger.info(f"查询响应时间: 平均{query_df['response_time_ms'].mean():.1f}ms, "
                           f"中位数{query_df['response_time_ms'].median():.1f}ms")
            
            logger.info(f"识别会话数: {results_df['session_id'].nunique()}")
            logger.info("="*60)
    
    except Exception as e:
        logger.error(f"分析过程中发生错误: {e}", exc_info=True)

def main():
    # 配置视频或音频路径
    video_path = (r"D:\videos\技能矩阵.mp4")
    
    # 如果视频不存在，使用现有的音频文件进行测试
    if not os.path.exists(video_path):
        logger.info(f"视频文件不存在: {video_path}")
        # 使用项目中现有的音频文件
        audio_path = r"D:\script\请求响应时间标定\请求响应时间标定\long_video.wav"
        if os.path.exists(audio_path):
            logger.info(f"使用音频文件进行测试: {audio_path}")
            # 创建分析器并直接分析音频
            test_audio_analysis(audio_path)
            return
        else:
            logger.error(f"音频文件也不存在: {audio_path}")
            return
    
    # 创建分析器
    analyzer = VoiceResponseAnalyzer()
    
    # 分析视频
    try:
        results = analyzer.analyze_video(video_path)
        
        if not results.empty:
            logger.info("\n" + "="*60)
            logger.info("分析结果预览")
            logger.info("="*60)
            print(results.to_string(index=False))
            logger.info("="*60)
        else:
            logger.warning("没有检测到有效的交互")
    
    except Exception as e:
        logger.error(f"分析过程中发生错误: {e}", exc_info=True)

if __name__ == "__main__":
    main()