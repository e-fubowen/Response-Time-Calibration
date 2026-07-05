# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release preparation
- Comprehensive documentation
- GitHub Actions CI/CD pipeline
- Pre-commit hooks
- Test suite with unit and integration tests

### Changed
- Improved code structure and organization
- Enhanced error handling and logging
- Optimized performance for large files

### Deprecated
- None

### Removed
- None

### Fixed
- None

### Security
- None

## [1.0.0] - 2026-07-04

### Added
- **Core Functionality**
  - Voice activity detection (VAD) using Silero VAD model
  - Automatic speech classification using DBSCAN clustering
  - High-precision onset/offset detection with multiple algorithms
  - ASR speech recognition using FunASR
  - Intelligent interaction pairing and response time calculation
  - Support for video and audio file processing

- **File Support**
  - Video formats: MP4, AVI, MOV, MKV
  - Audio formats: WAV, MP3, FLAC, M4A
  - Automatic audio extraction from video files

- **Configuration System**
  - YAML-based configuration files
  - Configurable VAD parameters
  - Adjustable classification settings
  - Customizable onset detection methods
  - Flexible interaction pairing rules
  - GPU acceleration options

- **Output and Reporting**
  - CSV export with detailed analysis results
  - Statistical summaries and performance metrics
  - Individual speech segment saving
  - Precision control for time measurements

- **Developer Tools**
  - Comprehensive test suite (unit and integration tests)
  - Performance optimization utilities
  - Batch processing capabilities
  - Pre-commit hooks for code quality
  - Type hints and documentation

- **Documentation**
  - User guide with detailed instructions
  - API documentation with examples
  - FAQ section with troubleshooting
  - Performance optimization guide
  - Batch processing examples

### Technical Details

#### Audio Processing Pipeline
1. **Audio Extraction**: Extract audio from video files using FFmpeg
2. **Voice Detection**: Use Silero VAD model to detect speech segments
3. **Speech Classification**: Classify segments as user/TTS using MFCC features and DBSCAN
4. **Onset Detection**: High-precision detection using energy, phase, spectral, and complex methods
5. **ASR Transcription**: Convert speech to text using FunASR
6. **Interaction Pairing**: Match user queries with system responses
7. **Response Time Calculation**: Calculate precise response times

#### Configuration Options
```yaml
# VAD Configuration
vad:
  model: silero
  min_speech_duration: 0.3s
  min_silence_duration: 0.5s
  energy_threshold: 0.01
  frame_size_ms: 10

# Classification Configuration
classification:
  clustering_method: dbscan
  eps: 0.3
  min_samples: 3
  tts_stability_threshold: 0.15

# Onset Detection Configuration
onset_detection:
  methods: [energy, phase, spectral, complex]
  precision_target: "10ms"
  enable_subpixel_refinement: true
  sample_rate: 16000

# ASR Configuration
asr:
  model: funasr
  language: zh
  use_gpu: false
  model_revision: "v2.0.4"
```

#### Output Format
The tool generates CSV files with the following columns:
- `sequence`: Interaction sequence number
- `session_id`: Conversation session identifier
- `type`: Interaction type ("唤醒响应" or "查询响应")
- `query_text`: User query text
- `reply_text`: System reply text
- `query_start/end`: Query start/end times (seconds)
- `reply_start/end`: Reply start/end times (seconds)
- `response_time_ms`: Response time in milliseconds
- `precision`: Measurement precision

### Performance Metrics
- **Processing Speed**: ~1x real-time for standard audio files
- **Memory Usage**: ~1GB for 10-minute audio files
- **Accuracy**: ±10ms for response time measurement
- **Supported File Sizes**: Up to 1GB per file

### Dependencies
- Python 3.8+
- PyTorch >= 2.0.0
- FunASR >= 1.0.0
- Silero VAD >= 5.0.0
- Librosa >= 0.10.0
- FFmpeg (for video processing)

### Installation
```bash
pip install -r requirements.txt
```

### Basic Usage
```python
from core.analyzer import VoiceResponseAnalyzer

analyzer = VoiceResponseAnalyzer()
results = analyzer.analyze_video("video.mp4")
results.to_csv("response_times.csv", index=False)
```

### Known Limitations
1. **GPU Support**: CUDA acceleration requires compatible hardware
2. **Language Support**: Currently optimized for Chinese speech recognition
3. **File Size**: Large files may require increased memory allocation
4. **Background Noise**: Performance may degrade with high background noise

### Future Enhancements
- [ ] Real-time audio processing support
- [ ] Multi-language speech recognition
- [ ] Advanced noise reduction algorithms
- [ ] Web-based interface
- [ ] Cloud processing support
- [ ] Additional ASR model support

---

## Version History

### Version 1.0.0 (2026-07-04)
- Initial release
- Complete audio/video processing pipeline
- Comprehensive documentation and examples
- CI/CD pipeline setup
- Test suite implementation