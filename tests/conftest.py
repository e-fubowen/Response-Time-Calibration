"""
Test configuration for pytest
"""

import pytest
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Test data directory
TEST_DATA_DIR = project_root / "data" / "test_data"
SAMPLE_AUDIO_DIR = TEST_DATA_DIR / "audio"
SAMPLE_VIDEO_DIR = TEST_DATA_DIR / "video"
SAMPLE_CONFIG_DIR = TEST_DATA_DIR / "config"

@pytest.fixture
def sample_audio_path():
    """Sample audio file path for testing"""
    return SAMPLE_AUDIO_DIR / "sample.wav"

@pytest.fixture
def sample_video_path():
    """Sample video file path for testing"""
    return SAMPLE_VIDEO_DIR / "sample.mp4"

@pytest.fixture
def sample_config_path():
    """Sample config file path for testing"""
    return SAMPLE_CONFIG_DIR / "test_config.yaml"

@pytest.fixture
def temp_output_dir(tmp_path):
    """Temporary directory for test outputs"""
    return tmp_path / "output"

@pytest.fixture
def mock_config():
    """Mock configuration for testing"""
    return {
        'vad': {
            'model': 'silero',
            'min_speech_duration': 0.3,
            'min_silence_duration': 0.5,
            'energy_threshold': 0.01,
            'frame_size_ms': 10
        },
        'classification': {
            'clustering_method': 'dbscan',
            'eps': 0.3,
            'min_samples': 3,
            'tts_stability_threshold': 0.15,
            'duration_std_threshold': 0.5,
            'min_segment_duration': 0.3
        },
        'onset_detection': {
            'methods': ['energy', 'phase', 'spectral', 'complex'],
            'precision_target': '10ms',
            'enable_subpixel_refinement': True,
            'sample_rate': 16000
        },
        'pairing': {
            'min_gap': 0.1,
            'max_wait': 10.0,
            'wakeup_keywords': ['小爱同学', '小爱', '你好小爱'],
            'exit_keywords': ['退出语音', '退出', '最初语音'],
            'clarification_keywords': ['请问', '您是想', '您是问']
        },
        'asr': {
            'model': 'funasr',
            'language': 'zh',
            'use_gpu': False,
            'model_revision': 'v2.0.4'
        },
        'output': {
            'csv_filename': 'test_response_times.csv',
            'save_segments': True,
            'segments_dir': 'test_segments',
            'precision_display': 2
        },
        'processing': {
            'use_cache': False,
            'cache_dir': None,
            'log_level': 'INFO'
        }
    }

# Test markers
def pytest_configure(config):
    """Configure pytest markers"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )

# Skip GPU tests if CUDA not available
def pytest_runtest_setup(item):
    """Setup for each test item"""
    if 'gpu' in item.keywords:
        try:
            import torch
            if not torch.cuda.is_available():
                pytest.skip("CUDA not available")
        except ImportError:
            pytest.skip("PyTorch not available")

# Skip if required dependencies are missing
def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    for item in items:
        # Skip tests requiring FFmpeg if not available
        if 'ffmpeg' in item.keywords:
            try:
                import subprocess
                subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                pytest.skip("FFmpeg not available")
        
        # Skip tests requiring FunASR if not available
        if 'funasr' in item.keywords:
            try:
                import funasr
            except ImportError:
                pytest.skip("FunASR not available")