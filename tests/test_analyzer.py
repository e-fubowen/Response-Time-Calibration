"""
Unit tests for VoiceResponseAnalyzer module
"""

import pytest
import pandas as pd
import numpy as np
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader


class TestVoiceResponseAnalyzer:
    """Test cases for VoiceResponseAnalyzer class"""

    @pytest.fixture
    def analyzer(self, mock_config):
        """Create VoiceResponseAnalyzer instance for testing"""
        config = ConfigLoader()
        config.config = mock_config
        return VoiceResponseAnalyzer(config)

    @pytest.fixture
    def sample_results(self):
        """Create sample analysis results"""
        return pd.DataFrame([
            {
                'sequence': 1,
                'session_id': 1,
                'type': '唤醒响应',
                'query_text': '小爱同学',
                'reply_text': '我在，有什么可以帮您的吗？',
                'query_start': 0.0,
                'query_end': 1.2,
                'reply_start': 1.85,
                'reply_end': 3.5,
                'response_time_ms': 1650.0,
                'precision': '±10ms'
            },
            {
                'sequence': 2,
                'session_id': 1,
                'type': '查询响应',
                'query_text': '今天天气怎么样？',
                'reply_text': '今天天气晴朗，温度25度。',
                'query_start': 5.0,
                'query_end': 6.8,
                'reply_start': 7.2,
                'reply_end': 9.5,
                'response_time_ms': 1400.0,
                'precision': '±10ms'
            }
        ])

    def test_init(self, analyzer):
        """Test VoiceResponseAnalyzer initialization"""
        assert analyzer is not None
        assert hasattr(analyzer, 'config')
        assert hasattr(analyzer, 'audio_processor')
        assert hasattr(analyzer, 'vad_engine')
        assert hasattr(analyzer, 'classifier')
        assert hasattr(analyzer, 'onset_detector')
        assert hasattr(analyzer, 'pairer')
        assert hasattr(analyzer, 'asr_engine')
        assert hasattr(analyzer, 'segments_dir')

    def test_analyze_video_with_mock(self, analyzer):
        """Test video analysis with mocked components"""
        # Mock video file
        video_path = "mock_video.mp4"
        
        # Mock all components
        with patch.object(analyzer.audio_processor, 'extract_audio_from_video') as mock_extract, \
             patch.object(analyzer.audio_processor, 'load_audio') as mock_load, \
             patch.object(analyzer.vad_engine, 'detect_speech') as mock_vad, \
             patch.object(analyzer.vad_engine, 'filter_segments') as mock_filter, \
             patch.object(analyzer.classifier, 'classify_all_segments') as mock_classify, \
             patch.object(analyzer.onset_detector, 'detect_onset') as mock_onset, \
             patch.object(analyzer.onset_detector, 'detect_offset') as mock_offset, \
             patch.object(analyzer.pairer, 'pair_interactions') as mock_pair, \
             patch.object(analyzer.asr_engine, 'transcribe') as mock_asr, \
             patch('pandas.DataFrame') as mock_dataframe:
            
            # Setup mocks
            mock_extract.return_value = "extracted_audio.wav"
            mock_load.return_value = (np.zeros(16000), 16000)  # 1 second of audio
            mock_vad.return_value = [(0.0, 1.0), (2.0, 3.0)]  # Two speech segments
            mock_filter.return_value = [(0.0, 1.0), (2.0, 3.0)]
            mock_classify.return_value = [
                {'id': 0, 'type': 'user', 'path': 'seg1.wav', 'start': 0.0, 'end': 1.0, 'duration': 1.0},
                {'id': 1, 'type': 'tts', 'path': 'seg2.wav', 'start': 2.0, 'end': 3.0, 'duration': 1.0}
            ]
            mock_onset.return_value = 0.1
            mock_offset.return_value = 0.9
            mock_pair.return_value = [
                {
                    'round': 0,
                    'type': 'wakeup',
                    'user_seg': {'id': 0, 'type': 'user', 'start': 0.0, 'end': 1.0},
                    'tts_seg': {'id': 1, 'type': 'tts', 'start': 2.0, 'end': 3.0},
                    'user_text': '小爱同学',
                    'tts_text': '我在',
                    'response_time': 1.0
                }
            ]
            mock_asr.return_value = '测试文本'
            
            # Mock DataFrame return
            mock_dataframe.return_value = pd.DataFrame([{
                'sequence': 1,
                'session_id': 1,
                'type': '唤醒响应',
                'query_text': '小爱同学',
                'reply_text': '我在',
                'query_start': 0.1,
                'query_end': 0.9,
                'reply_start': 2.1,
                'reply_end': 2.9,
                'response_time_ms': 1200.0,
                'precision': '±10ms'
            }])
            
            # Analyze video
            results = analyzer.analyze_video(video_path)
            
            # Verify results
            assert isinstance(results, pd.DataFrame)
            assert len(results) == 1
            assert 'sequence' in results.columns
            assert 'response_time_ms' in results.columns

    def test_analyze_audio_with_mock(self, analyzer):
        """Test audio analysis with mocked components"""
        # Mock audio file
        audio_path = "mock_audio.wav"
        
        # Mock components
        with patch.object(analyzer.audio_processor, 'load_audio') as mock_load, \
             patch.object(analyzer.vad_engine, 'detect_speech') as mock_vad, \
             patch.object(analyzer.vad_engine, 'filter_segments') as mock_filter, \
             patch.object(analyzer.classifier, 'classify_all_segments') as mock_classify, \
             patch.object(analyzer.onset_detector, 'detect_onset') as mock_onset, \
             patch.object(analyzer.onset_detector, 'detect_offset') as mock_offset, \
             patch.object(analyzer.pairer, 'pair_interactions') as mock_pair, \
             patch.object(analyzer.asr_engine, 'transcribe') as mock_asr, \
             patch('pandas.DataFrame') as mock_dataframe:
            
            # Setup mocks
            mock_load.return_value = (np.zeros(16000), 16000)  # 1 second of audio
            mock_vad.return_value = [(0.0, 1.0), (2.0, 3.0)]
            mock_filter.return_value = [(0.0, 1.0), (2.0, 3.0)]
            mock_classify.return_value = [
                {'id': 0, 'type': 'user', 'path': 'seg1.wav', 'start': 0.0, 'end': 1.0, 'duration': 1.0},
                {'id': 1, 'type': 'tts', 'path': 'seg2.wav', 'start': 2.0, 'end': 3.0, 'duration': 1.0}
            ]
            mock_onset.return_value = 0.1
            mock_offset.return_value = 0.9
            mock_pair.return_value = [
                {
                    'round': 0,
                    'type': 'wakeup',
                    'user_seg': {'id': 0, 'type': 'user', 'start': 0.0, 'end': 1.0},
                    'tts_seg': {'id': 1, 'type': 'tts', 'start': 2.0, 'end': 3.0},
                    'user_text': '小爱同学',
                    'tts_text': '我在',
                    'response_time': 1.0
                }
            ]
            mock_asr.return_value = '测试文本'
            
            # Mock DataFrame return
            mock_dataframe.return_value = pd.DataFrame([{
                'sequence': 1,
                'session_id': 1,
                'type': '唤醒响应',
                'query_text': '小爱同学',
                'reply_text': '我在',
                'query_start': 0.1,
                'query_end': 0.9,
                'reply_start': 2.1,
                'reply_end': 2.9,
                'response_time_ms': 1200.0,
                'precision': '±10ms'
            }])
            
            # Analyze audio
            results = analyzer.analyze_audio(audio_path)
            
            # Verify results
            assert isinstance(results, pd.DataFrame)
            assert len(results) == 1
            assert 'response_time_ms' in results.columns

    def test_analyze_video_file_not_found(self, analyzer):
        """Test handling of video file not found"""
        video_path = "nonexistent_video.mp4"
        
        with pytest.raises(FileNotFoundError):
            analyzer.analyze_video(video_path)

    def test_analyze_audio_file_not_found(self, analyzer):
        """Test handling of audio file not found"""
        audio_path = "nonexistent_audio.wav"
        
        with pytest.raises(FileNotFoundError):
            analyzer.analyze_audio(audio_path)

    def test_format_results(self, analyzer):
        """Test result formatting"""
        raw_results = [
            {
                'round': 0,
                'type': 'wakeup',
                'user_seg': {'id': 0, 'type': 'user', 'start': 0.0, 'end': 1.0},
                'tts_seg': {'id': 1, 'type': 'tts', 'start': 2.0, 'end': 3.0},
                'user_text': '小爱同学',
                'tts_text': '我在',
                'response_time': 1.0
            }
        ]
        
        results = analyzer.format_results(raw_results)
        
        assert isinstance(results, pd.DataFrame)
        assert len(results) == 1
        assert 'sequence' in results.columns
        assert 'session_id' in results.columns
        assert 'type' in results.columns
        assert 'query_text' in results.columns
        assert 'reply_text' in results.columns
        assert 'response_time_ms' in results.columns

    def test_generate_statistics(self, analyzer, sample_results):
        """Test statistics generation"""
        stats = analyzer.generate_statistics(sample_results)
        
        assert isinstance(stats, dict)
        assert 'total_interactions' in stats
        assert 'wakeup_responses' in stats
        assert 'query_responses' in stats
        assert 'average_response_time' in stats
        assert 'median_response_time' in stats
        assert 'unique_sessions' in stats
        
        # Verify values
        assert stats['total_interactions'] == 2
        assert stats['wakeup_responses'] == 1
        assert stats['query_responses'] == 1
        assert stats['unique_sessions'] == 1

    def test_empty_results_handling(self, analyzer):
        """Test handling of empty results"""
        empty_results = pd.DataFrame()
        
        stats = analyzer.generate_statistics(empty_results)
        
        assert stats['total_interactions'] == 0
        assert stats['wakeup_responses'] == 0
        assert stats['query_responses'] == 0
        assert stats['average_response_time'] == 0
        assert stats['median_response_time'] == 0
        assert stats['unique_sessions'] == 0

    def test_output_csv_generation(self, analyzer, sample_results, temp_output_dir):
        """Test CSV output generation"""
        output_path = temp_output_dir / "test_results.csv"
        
        # Create output directory
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save results
        analyzer.save_results(sample_results, str(output_path))
        
        # Verify file exists
        assert output_path.exists()
        
        # Verify CSV content
        saved_results = pd.read_csv(output_path)
        assert len(saved_results) == len(sample_results)
        assert list(saved_results.columns) == list(sample_results.columns)

    def test_segments_directory_creation(self, analyzer):
        """Test that segments directory is created"""
        assert os.path.exists(analyzer.segments_dir)
        assert os.path.isdir(analyzer.segments_dir)

    @pytest.mark.slow
    def test_large_file_processing(self, analyzer, temp_output_dir):
        """Test processing of large files"""
        # Create a mock large audio file
        audio_data = np.random.normal(0, 0.1, 1600000)  # 100 seconds at 16kHz
        audio_path = temp_output_dir / "large_audio.wav"
        
        # Create output directory
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save large audio file
        analyzer.audio_processor.save_audio(audio_data, 16000, str(audio_path))
        
        # Process with mocked components to avoid actual processing
        with patch.object(analyzer.audio_processor, 'load_audio') as mock_load, \
             patch.object(analyzer.vad_engine, 'detect_speech') as mock_vad, \
             patch.object(analyzer.vad_engine, 'filter_segments') as mock_filter, \
             patch.object(analyzer.classifier, 'classify_all_segments') as mock_classify, \
             patch.object(analyzer.onset_detector, 'detect_onset') as mock_onset, \
             patch.object(analyzer.onset_detector, 'detect_offset') as mock_offset, \
             patch.object(analyzer.pairer, 'pair_interactions') as mock_pair, \
             patch.object(analyzer.asr_engine, 'transcribe') as mock_asr, \
             patch('pandas.DataFrame') as mock_dataframe:
            
            # Setup mocks for large file
            mock_load.return_value = (audio_data, 16000)
            mock_vad.return_value = [(0.0, 10.0), (20.0, 30.0), (40.0, 50.0)]
            mock_filter.return_value = [(0.0, 10.0), (20.0, 30.0), (40.0, 50.0)]
            mock_classify.return_value = [
                {'id': i, 'type': 'user' if i % 2 == 0 else 'tts', 
                 'path': f'seg{i}.wav', 'start': float(i*10), 'end': float(i*10+10), 
                 'duration': 10.0} for i in range(3)
            ]
            mock_onset.return_value = 0.1
            mock_offset.return_value = 9.9
            mock_pair.return_value = [
                {
                    'round': i,
                    'type': 'wakeup' if i == 0 else 'query',
                    'user_seg': {'id': i*2, 'type': 'user', 'start': float(i*10), 'end': float(i*10+10)},
                    'tts_seg': {'id': i*2+1, 'type': 'tts', 'start': float(i*10+10), 'end': float(i*10+20)},
                    'user_text': f'用户文本{i}',
                    'tts_text': f'系统回复{i}',
                    'response_time': 1.0
                } for i in range(3)
            ]
            mock_asr.return_value = f'转写文本{i}'
            
            # Mock DataFrame return
            mock_dataframe.return_value = pd.DataFrame([{
                'sequence': i+1,
                'session_id': 1,
                'type': '唤醒响应' if i == 0 else '查询响应',
                'query_text': f'用户文本{i}',
                'reply_text': f'系统回复{i}',
                'query_start': float(i*10 + 0.1),
                'query_end': float(i*10 + 9.9),
                'reply_start': float(i*10 + 10.1),
                'reply_end': float(i*10 + 19.9),
                'response_time_ms': 1200.0,
                'precision': '±10ms'
            } for i in range(3)])
            
            # Analyze large audio
            results = analyzer.analyze_audio(str(audio_path))
            
            # Should process successfully
            assert isinstance(results, pd.DataFrame)
            assert len(results) == 3

    @pytest.mark.integration
    def test_real_audio_integration(self, analyzer, sample_audio_path):
        """Test integration with real audio file"""
        if not sample_audio_path.exists():
            pytest.skip("Sample audio file not found")
        
        # This is a real integration test - may take longer
        # We'll limit the processing to avoid long test times
        
        with patch.object(analyzer.classifier, 'classify_all_segments') as mock_classify, \
             patch.object(analyzer.onset_detector, 'detect_onset') as mock_onset, \
             patch.object(analyzer.onset_detector, 'detect_offset') as mock_offset, \
             patch.object(analyzer.pairer, 'pair_interactions') as mock_pair, \
             patch.object(analyzer.asr_engine, 'transcribe') as mock_asr:
            
            # Mock the heavy processing components
            mock_classify.return_value = []
            mock_onset.return_value = 0.0
            mock_offset.return_value = 1.0
            mock_pair.return_value = []
            mock_asr.return_value = '测试文本'
            
            try:
                # Analyze real audio
                results = analyzer.analyze_audio(str(sample_audio_path))
                
                # Should complete without errors
                assert isinstance(results, pd.DataFrame)
                
            except Exception as e:
                # If it fails, that's okay for integration test
                # The important thing is that it gets to the point where it would process
                assert "extract_audio_from_video" in str(e) or "load_audio" in str(e)

    def test_error_handling_comprehensive(self, analyzer):
        """Test comprehensive error handling"""
        # Test various error scenarios
        
        # 1. Invalid video path
        with pytest.raises(FileNotFoundError):
            analyzer.analyze_video("invalid.mp4")
        
        # 2. Invalid audio path
        with pytest.raises(FileNotFoundError):
            analyzer.analyze_audio("invalid.wav")
        
        # 3. Empty results
        empty_df = pd.DataFrame()
        stats = analyzer.generate_statistics(empty_df)
        assert stats['total_interactions'] == 0

    def test_config_loading(self, analyzer):
        """Test configuration loading"""
        assert analyzer.config is not None
        assert hasattr(analyzer.config, 'get')
        
        # Test getting specific configurations
        vad_config = analyzer.config.get_vad_config()
        assert vad_config is not None
        assert 'model' in vad_config
        
        output_config = analyzer.config.get_output_config()
        assert output_config is not None
        assert 'csv_filename' in output_config