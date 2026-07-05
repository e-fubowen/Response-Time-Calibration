"""
Unit tests for AudioProcessor module
"""

import pytest
import numpy as np
import os
import tempfile
from pathlib import Path

from core.audio_processor import AudioProcessor
from utils.config_loader import ConfigLoader


class TestAudioProcessor:
    """Test cases for AudioProcessor class"""

    @pytest.fixture
    def audio_processor(self, mock_config):
        """Create AudioProcessor instance for testing"""
        config = ConfigLoader()
        config.config = mock_config
        return AudioProcessor(config)

    @pytest.fixture
    def sample_audio_data(self):
        """Create sample audio data for testing"""
        sr = 16000
        duration = 3.0
        t = np.linspace(0, duration, int(sr * duration))
        
        # Generate a 440Hz sine wave
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * t)
        
        return audio_data, sr

    def test_init(self, audio_processor):
        """Test AudioProcessor initialization"""
        assert audio_processor is not None
        assert hasattr(audio_processor, 'config')
        assert hasattr(audio_processor, 'sample_rate')

    def test_load_audio_file(self, audio_processor, sample_audio_path):
        """Test loading audio from file"""
        if not sample_audio_path.exists():
            pytest.skip("Sample audio file not found")
        
        audio_data, sr = audio_processor.load_audio(str(sample_audio_path))
        
        assert isinstance(audio_data, np.ndarray)
        assert sr == 16000
        assert len(audio_data) > 0

    def test_save_audio(self, audio_processor, sample_audio_data, temp_output_dir):
        """Test saving audio to file"""
        audio_data, sr = sample_audio_data
        output_path = temp_output_dir / "test_output.wav"
        
        # Create output directory
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save audio
        audio_processor.save_audio(audio_data, sr, str(output_path))
        
        # Verify file exists
        assert output_path.exists()
        
        # Verify saved audio can be loaded
        loaded_audio, loaded_sr = audio_processor.load_audio(str(output_path))
        assert loaded_sr == sr
        assert len(loaded_audio) == len(audio_data)

    def test_extract_audio_from_video(self, audio_processor, sample_video_path, temp_output_dir):
        """Test extracting audio from video"""
        if not sample_video_path.exists():
            pytest.skip("Sample video file not found")
        
        output_path = temp_output_dir / "extracted_audio.wav"
        
        # Create output directory
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract audio
        extracted_path = audio_processor.extract_audio_from_video(
            str(sample_video_path), str(output_path)
        )
        
        # Verify file exists
        assert Path(extracted_path).exists()
        
        # Verify extracted audio can be loaded
        audio_data, sr = audio_processor.load_audio(extracted_path)
        assert isinstance(audio_data, np.ndarray)
        assert sr > 0

    def test_calculate_energy(self, audio_processor, sample_audio_data):
        """Test energy calculation"""
        audio_data, sr = sample_audio_data
        
        energy = audio_processor.calculate_energy(audio_data)
        
        assert isinstance(energy, np.ndarray)
        assert len(energy) == len(audio_data)
        assert np.all(energy >= 0)

    def test_audio_resampling(self, audio_processor, sample_audio_data):
        """Test audio resampling"""
        audio_data, original_sr = sample_audio_data
        target_sr = 8000
        
        # Resample
        resampled_audio = audio_processor.resample_audio(
            audio_data, original_sr, target_sr
        )
        
        assert len(resampled_audio) < len(audio_data)  # Lower sample rate = shorter duration
        assert np.all(np.isfinite(resampled_audio))  # No NaN or infinite values

    def test_audio_normalization(self, audio_processor, sample_audio_data):
        """Test audio normalization"""
        audio_data, sr = sample_audio_data
        
        # Create unnormalized audio
        unnormalized = audio_data * 2.0  # Double the amplitude
        
        # Normalize
        normalized = audio_processor.normalize_audio(unnormalized)
        
        # Check normalization
        assert np.max(np.abs(normalized)) <= 1.0
        assert not np.allclose(normalized, unnormalized)

    def test_audio_denoising(self, audio_processor, sample_audio_data):
        """Test audio denoising"""
        audio_data, sr = sample_audio_data
        
        # Add noise
        noise = np.random.normal(0, 0.1, len(audio_data))
        noisy_audio = audio_data + noise
        
        # Denoise
        denoised = audio_processor.denoise_audio(noisy_audio, sr)
        
        assert len(denoised) == len(audio_data)
        assert np.all(np.isfinite(denoised))

    def test_invalid_audio_file(self, audio_processor):
        """Test handling of invalid audio file"""
        invalid_path = "nonexistent_file.wav"
        
        with pytest.raises(FileNotFoundError):
            audio_processor.load_audio(invalid_path)

    def test_empty_audio_data(self, audio_processor):
        """Test handling of empty audio data"""
        empty_audio = np.array([])
        
        with pytest.raises(ValueError):
            audio_processor.save_audio(empty_audio, 16000, "empty.wav")

    def test_invalid_sample_rate(self, audio_processor, sample_audio_data):
        """Test handling of invalid sample rate"""
        audio_data, sr = sample_audio_data
        
        with pytest.raises(ValueError):
            audio_processor.save_audio(audio_data, 0, "invalid_sr.wav")  # Zero sample rate
        
        with pytest.raises(ValueError):
            audio_processor.save_audio(audio_data, -1, "invalid_sr.wav")  # Negative sample rate

    @pytest.mark.slow
    def test_large_audio_file(self, audio_processor, temp_output_dir):
        """Test handling of large audio file"""
        # Create a large audio file (10 seconds)
        sr = 16000
        duration = 10.0
        audio_data = np.random.normal(0, 0.1, int(sr * duration))
        
        output_path = temp_output_dir / "large_audio.wav"
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save and load large file
        audio_processor.save_audio(audio_data, sr, str(output_path))
        loaded_audio, loaded_sr = audio_processor.load_audio(str(output_path))
        
        assert len(loaded_audio) == len(audio_data)
        assert loaded_sr == sr

    @pytest.mark.integration
    def test_pipeline_integration(self, audio_processor, sample_video_path, temp_output_dir):
        """Test complete audio processing pipeline"""
        if not sample_video_path.exists():
            pytest.skip("Sample video file not found")
        
        # Create output directory
        temp_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract audio from video
        audio_path = temp_output_dir / "extracted.wav"
        extracted_path = audio_processor.extract_audio_from_video(
            str(sample_video_path), str(audio_path)
        )
        
        # Load extracted audio
        audio_data, sr = audio_processor.load_audio(extracted_path)
        
        # Process audio
        energy = audio_processor.calculate_energy(audio_data)
        normalized = audio_processor.normalize_audio(audio_data)
        
        # Save processed audio
        processed_path = temp_output_dir / "processed.wav"
        audio_processor.save_audio(normalized, sr, str(processed_path))
        
        # Verify all steps completed successfully
        assert Path(extracted_path).exists()
        assert Path(processed_path).exists()
        assert len(audio_data) > 0
        assert len(energy) == len(audio_data)
        assert np.max(np.abs(normalized)) <= 1.0