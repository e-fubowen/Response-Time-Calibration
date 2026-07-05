"""
Unit tests for VADEngine module
"""

import pytest
import numpy as np
import os
from unittest.mock import Mock, patch

from core.vad_engine import VADEngine
from utils.config_loader import ConfigLoader


class TestVADEngine:
    """Test cases for VADEngine class"""

    @pytest.fixture
    def vad_engine(self, mock_config):
        """Create VADEngine instance for testing"""
        config = ConfigLoader()
        config.config = mock_config
        return VADEngine(config)

    @pytest.fixture
    def sample_audio_data(self):
        """Create sample audio data with speech segments"""
        sr = 16000
        duration = 10.0
        t = np.linspace(0, duration, int(sr * duration))
        
        # Create audio with speech-like segments
        audio_data = np.zeros(int(sr * duration))
        
        # Add speech segments (simulated)
        speech_segments = [
            (1.0, 2.5),   # Speech from 1.0s to 2.5s
            (4.0, 5.2),   # Speech from 4.0s to 5.2s
            (7.0, 8.8),   # Speech from 7.0s to 8.8s
        ]
        
        for start, end in speech_segments:
            start_idx = int(start * sr)
            end_idx = int(end * sr)
            # Generate speech-like signal (sine wave with noise)
            speech_signal = 0.3 * np.sin(2 * np.pi * 440 * t[start_idx:end_idx]) + \
                           0.1 * np.random.normal(0, 1, end_idx - start_idx)
            audio_data[start_idx:end_idx] = speech_signal
        
        return audio_data, sr

    def test_init(self, vad_engine):
        """Test VADEngine initialization"""
        assert vad_engine is not None
        assert hasattr(vad_engine, 'config')
        assert hasattr(vad_engine, 'model')
        assert vad_engine.model is not None

    def test_load_model(self, vad_engine):
        """Test VAD model loading"""
        # This test verifies that the model loads without error
        assert vad_engine.model is not None
        
        # Test model prediction capability
        # Create a small test audio segment
        test_audio = np.random.normal(0, 0.1, 1600)  # 0.1 second at 16kHz
        prediction = vad_engine.model(torch.FloatTensor(test_audio).unsqueeze(0))
        assert prediction.shape[1] == 2  # Should have 2 outputs (speech, non-speech)

    def test_detect_speech(self, vad_engine, sample_audio_data):
        """Test speech detection"""
        audio_data, sr = sample_audio_data
        
        # Detect speech
        segments = vad_engine.detect_speech(audio_data)
        
        # Verify results
        assert isinstance(segments, list)
        assert len(segments) > 0
        
        # Check segment format
        for segment in segments:
            assert isinstance(segment, tuple)
            assert len(segment) == 2
            assert isinstance(segment[0], (int, float))  # Start time
            assert isinstance(segment[1], (int, float))  # End time
            assert segment[0] < segment[1]  # Start < End

    def test_filter_segments(self, vad_engine, sample_audio_data):
        """Test speech segment filtering"""
        audio_data, sr = sample_audio_data
        
        # Detect raw segments
        raw_segments = vad_engine.detect_speech(audio_data)
        
        # Create mock Pydub audio object
        with patch('core.audio_processor.AudioProcessor.load_audio_pydub') as mock_load:
            mock_audio = Mock()
            mock_load.return_value = mock_audio
            
            # Filter segments
            filtered_segments = vad_engine.filter_segments(raw_segments, mock_audio, Mock())
        
        # Verify results
        assert isinstance(filtered_segments, list)
        assert len(filtered_segments) <= len(raw_segments)  # Filtering should reduce segments
        
        # Check filtered segment format
        for segment in filtered_segments:
            assert isinstance(segment, tuple)
            assert len(segment) == 2
            assert isinstance(segment[0], (int, float))
            assert isinstance(segment[1], (int, float))

    def test_min_speech_duration_filtering(self, vad_engine):
        """Test filtering of segments below minimum speech duration"""
        # Create audio with very short segments
        sr = 16000
        audio_data = np.zeros(int(sr * 2.0))  # 2 seconds of silence
        
        # Add very short speech segments
        audio_data[100:200] = 0.1 * np.random.normal(0, 1, 100)  # 0.00625 seconds
        audio_data[1000:1100] = 0.1 * np.random.normal(0, 1, 100)  # 0.00625 seconds
        
        # Detect segments
        segments = vad_engine.detect_speech(audio_data)
        
        # Filter segments
        mock_audio = Mock()
        filtered_segments = vad_engine.filter_segments(segments, mock_audio, Mock())
        
        # Very short segments should be filtered out
        for segment in filtered_segments:
            duration = segment[1] - segment[0]
            assert duration >= vad_engine.config.get('vad', {}).get('min_speech_duration', 0.3)

    def test_energy_threshold_filtering(self, vad_engine):
        """Test filtering based on energy threshold"""
        # Create low-energy audio
        sr = 16000
        audio_data = 0.001 * np.random.normal(0, 1, int(sr * 1.0))  # Very low energy
        
        # Detect segments
        segments = vad_engine.detect_speech(audio_data)
        
        # Should have few or no segments due to low energy
        assert len(segments) <= 2  # Allow some tolerance

    def test_empty_audio(self, vad_engine):
        """Test handling of empty audio"""
        empty_audio = np.array([])
        
        segments = vad_engine.detect_speech(empty_audio)
        
        # Should return empty list
        assert segments == []

    def test_silence_audio(self, vad_engine):
        """Test handling of silence audio"""
        sr = 16000
        silence = np.zeros(int(sr * 2.0))  # 2 seconds of silence
        
        segments = vad_engine.detect_speech(silence)
        
        # Should return empty list or very few segments
        assert len(segments) <= 1  # Allow some noise

    def test_continuous_speech(self, vad_engine):
        """Test handling of continuous speech"""
        sr = 16000
        duration = 5.0
        t = np.linspace(0, duration, int(sr * duration))
        
        # Create continuous speech-like signal
        speech_signal = 0.3 * np.sin(2 * np.pi * 440 * t) + \
                       0.1 * np.random.normal(0, 1, int(sr * duration))
        
        segments = vad_engine.detect_speech(speech_signal)
        
        # Should detect speech
        assert len(segments) > 0
        assert segments[0][0] == 0.0  # Should start at beginning
        assert segments[-1][1] == duration  # Should end at end

    def test_segment_merging(self, vad_engine):
        """Test merging of close speech segments"""
        sr = 16000
        duration = 3.0
        audio_data = np.zeros(int(sr * duration))
        
        # Create two close speech segments
        audio_data[1000:2000] = 0.3 * np.random.normal(0, 1, 1000)  # 0.0625s - 0.125s
        audio_data[2500:3500] = 0.3 * np.random.normal(0, 1, 1000)  # 0.15625s - 0.21875s
        
        segments = vad_engine.detect_speech(audio_data)
        
        # Should merge close segments or detect them separately
        assert len(segments) >= 1  # At least one segment

    @pytest.mark.slow
    def test_large_audio_file(self, vad_engine):
        """Test handling of large audio file"""
        sr = 16000
        duration = 30.0  # 30 seconds
        audio_data = 0.3 * np.random.normal(0, 1, int(sr * duration))
        
        # Add some speech segments
        audio_data[int(5.0*sr):int(7.0*sr)] = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, 2.0, int(2.0*sr)))
        audio_data[int(15.0*sr):int(17.0*sr)] = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, 2.0, int(2.0*sr)))
        
        segments = vad_engine.detect_speech(audio_data)
        
        # Should detect speech in large file
        assert len(segments) > 0

    @pytest.mark.gpu
    def test_gpu_acceleration(self, vad_engine, sample_audio_data):
        """Test GPU acceleration for VAD"""
        audio_data, sr = sample_audio_data
        
        # Test with GPU if available
        try:
            import torch
            if torch.cuda.is_available():
                # Test GPU processing
                segments_gpu = vad_engine.detect_speech(audio_data)
                
                # Should work same as CPU
                assert isinstance(segments_gpu, list)
                assert len(segments_gpu) > 0
        except ImportError:
            pytest.skip("PyTorch not available")

    def test_vad_parameters_configurable(self, mock_config):
        """Test that VAD parameters are configurable"""
        # Test with different parameters
        test_config = mock_config.copy()
        test_config['vad'] = {
            'model': 'silero',
            'min_speech_duration': 0.5,  # Longer minimum duration
            'min_silence_duration': 1.0,  # Longer minimum silence
            'energy_threshold': 0.02,     # Higher energy threshold
            'frame_size_ms': 20          # Larger frame size
        }
        
        config = ConfigLoader()
        config.config = test_config
        vad_engine = VADEngine(config)
        
        # Create test audio
        sr = 16000
        audio_data = 0.3 * np.random.normal(0, 1, int(sr * 3.0))
        
        # Should work with different parameters
        segments = vad_engine.detect_speech(audio_data)
        assert isinstance(segments, list)

    @pytest.mark.integration
    def test_vad_with_real_audio(self, vad_engine, sample_audio_path):
        """Test VAD with real audio file"""
        if not sample_audio_path.exists():
            pytest.skip("Sample audio file not found")
        
        from core.audio_processor import AudioProcessor
        
        # Load real audio
        processor = AudioProcessor(vad_engine.config)
        audio_data, sr = processor.load_audio(str(sample_audio_path))
        
        # Detect speech
        segments = vad_engine.detect_speech(audio_data)
        
        # Should work with real audio
        assert isinstance(segments, list)
        # May have segments depending on the audio content

    def test_segment_time_format(self, vad_engine, sample_audio_data):
        """Test that segment times are in correct format"""
        audio_data, sr = sample_audio_data
        
        segments = vad_engine.detect_speech(audio_data)
        
        # Verify time format and reasonable values
        for segment in segments:
            start_time, end_time = segment
            
            # Should be numeric
            assert isinstance(start_time, (int, float))
            assert isinstance(end_time, (int, float))
            
            # Should be non-negative
            assert start_time >= 0
            assert end_time >= 0
            
            # Start should be less than end
            assert start_time < end_time
            
            # Should be within audio duration
            assert start_time <= len(audio_data) / sr
            assert end_time <= len(audio_data) / sr