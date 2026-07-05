#!/usr/bin/env python3
"""
Test data generator for Response Time Calibration

This script generates synthetic audio and video files for testing purposes.
"""

import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path
import subprocess
import json
from datetime import datetime, timedelta

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.audio_processor import AudioProcessor
from utils.config_loader import ConfigLoader


class TestDataGenerator:
    """Generate test data for Response Time Calibration"""
    
    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or project_root / "data" / "test_data"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.audio_dir = self.output_dir / "audio"
        self.video_dir = self.output_dir / "video"
        self.config_dir = self.output_dir / "config"
        
        for dir_path in [self.audio_dir, self.video_dir, self.config_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Initialize audio processor
        self.config = ConfigLoader()
        self.audio_processor = AudioProcessor(self.config)
        
        # Sample rate
        self.sr = 16000
        
    def generate_sine_wave(self, duration: float, frequency: float = 440, amplitude: float = 0.5) -> np.ndarray:
        """Generate a sine wave"""
        t = np.linspace(0, duration, int(self.sr * duration))
        return amplitude * np.sin(2 * np.pi * frequency * t)
    
    def generate_speech_like(self, duration: float, pitch_freq: float = 440, noise_level: float = 0.1) -> np.ndarray:
        """Generate speech-like audio"""
        t = np.linspace(0, duration, int(self.sr * duration))
        
        # Generate fundamental frequency with variations
        pitch_variation = 1 + 0.1 * np.sin(2 * np.pi * 2 * t)  # 2Hz pitch variation
        fundamental = pitch_freq * pitch_variation
        
        # Generate harmonics
        audio = np.zeros_like(t)
        for harmonic in [1, 2, 3, 4, 5]:
            harmonic_freq = fundamental * harmonic
            harmonic_amp = amplitude / harmonic  # Decrease amplitude for higher harmonics
            audio += harmonic_amp * np.sin(2 * np.pi * harmonic_freq * t)
        
        # Add noise
        noise = noise_level * np.random.normal(0, 1, len(t))
        audio += noise
        
        # Normalize
        audio = np.clip(audio, -1, 1)
        
        return audio
    
    def generate_silence(self, duration: float) -> np.ndarray:
        """Generate silence"""
        return np.zeros(int(self.sr * duration))
    
    def generate_audio_file(self, name: str, segments: list, sr: int = 16000) -> Path:
        """Generate an audio file with specified segments"""
        audio_data = np.array([])
        
        for segment_type, duration in segments:
            if segment_type == "speech":
                segment_data = self.generate_speech_like(duration)
            elif segment_type == "silence":
                segment_data = self.generate_silence(duration)
            elif segment_type == "tone":
                segment_data = self.generate_sine_wave(duration)
            else:
                segment_data = self.generate_silence(duration)
            
            audio_data = np.concatenate([audio_data, segment_data])
        
        # Save audio file
        output_path = self.audio_dir / f"{name}.wav"
        self.audio_processor.save_audio(audio_data, sr, str(output_path))
        
        return output_path
    
    def generate_video_file(self, name: str, audio_path: Path) -> Path:
        """Generate a video file with the given audio"""
        video_path = self.video_dir / f"{name}.mp4"
        
        # Create a simple video with black screen and the given audio
        cmd = [
            "ffmpeg",
            "-f", "lavfi",           # Use libavfilter virtual input
            "-i", f"testsrc2=duration=10:size=640x480:rate=30",  # Generate test video
            "-i", str(audio_path),   # Add audio
            "-c:v", "libx264",       # Video codec
            "-c:a", "aac",           # Audio codec
            "-t", "10",              # Duration (10 seconds)
            "-shortest",             # Match shortest input (video or audio)
            "-y",                    # Overwrite output file
            str(video_path)
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return video_path
        except subprocess.CalledProcessError as e:
            print(f"Error generating video: {e}")
            return None
    
    def generate_test_audio_simple(self) -> Path:
        """Generate a simple test audio file"""
        segments = [
            ("silence", 1.0),    # 1 second silence
            ("speech", 2.0),     # 2 seconds speech
            ("silence", 0.5),    # 0.5 second silence
            ("speech", 1.5),     # 1.5 seconds speech
            ("silence", 1.0),    # 1 second silence
        ]
        
        return self.generate_audio_file("simple_test", segments)
    
    def generate_test_audio_complex(self) -> Path:
        """Generate a complex test audio file with multiple interactions"""
        segments = []
        
        # Generate multiple interactions
        for i in range(5):
            segments.append(("silence", 0.5))  # Brief silence
            segments.append(("speech", 1.2))   # User query
            segments.append(("silence", 0.3))  # Brief silence
            segments.append(("speech", 1.8))   # System response
            segments.append(("silence", 1.0))  # Gap between interactions
        
        return self.generate_audio_file("complex_test", segments)
    
    def generate_test_audio_long(self) -> Path:
        """Generate a long test audio file"""
        segments = []
        
        # Generate 30 seconds of audio
        total_duration = 30.0
        current_time = 0.0
        
        while current_time < total_duration:
            segments.append(("silence", 0.5))
            segments.append(("speech", min(2.0, total_duration - current_time - 0.5)))
            segments.append(("silence", 1.0))
            current_time += 3.5
        
        return self.generate_audio_file("long_test", segments)
    
    def generate_test_audio_with_variations(self) -> Path:
        """Generate test audio with various speech characteristics"""
        segments = []
        
        # Different types of speech
        for i in range(3):
            segments.append(("silence", 1.0))
            
            # Normal speech
            segments.append(("speech", 2.0))
            
            # Higher pitch
            segments.append(("silence", 0.5))
            segments.append(("tone", 1.0))  # High frequency tone
            
            # Lower pitch
            segments.append(("silence", 0.5))
            segments.append(("tone", 1.0, 220))  # Low frequency tone
        
        return self.generate_audio_file("variations_test", segments)
    
    def generate_test_video_simple(self) -> Path:
        """Generate a simple test video"""
        audio_path = self.generate_test_audio_simple()
        return self.generate_video_file("simple_test", audio_path)
    
    def generate_test_video_complex(self) -> Path:
        """Generate a complex test video"""
        audio_path = self.generate_test_audio_complex()
        return self.generate_video_file("complex_test", audio_path)
    
    def generate_test_config(self) -> Path:
        """Generate a test configuration file"""
        test_config = {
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
        
        output_path = self.config_dir / "test_config.yaml"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            import yaml
            yaml.dump(test_config, f, default_flow_style=False, allow_unicode=True)
        
        return output_path
    
    def generate_expected_results(self, audio_file: str, interaction_count: int, 
                                avg_response_time: float) -> Path:
        """Generate expected results for testing"""
        results = []
        
        for i in range(interaction_count):
            # Generate realistic response times with some variation
            response_time = avg_response_time + np.random.normal(0, 100)  # ±100ms variation
            response_time = max(100, min(2000, response_time))  # Clamp between 100ms and 2s
            
            # Generate timestamps
            query_start = i * 3.0  # Every 3 seconds
            query_end = query_start + 1.2
            reply_start = query_end + response_time / 1000  # Convert ms to seconds
            reply_end = reply_start + 1.8
            
            results.append({
                'sequence': i + 1,
                'session_id': 1,
                'type': '唤醒响应' if i == 0 else '查询响应',
                'query_text': f'测试查询{i+1}',
                'reply_text': f'测试回复{i+1}',
                'query_start': round(query_start, 3),
                'query_end': round(query_end, 3),
                'reply_start': round(reply_start, 3),
                'reply_end': round(reply_end, 3),
                'response_time_ms': round(response_time, 2),
                'precision': '±10ms'
            })
        
        # Convert to DataFrame and save
        df = pd.DataFrame(results)
        output_path = self.output_dir / f"expected_{audio_file}_results.csv"
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        
        return output_path
    
    def generate_test_manifest(self) -> Path:
        """Generate a test manifest file"""
        manifest = {
            'generated_at': datetime.now().isoformat(),
            'audio_files': [],
            'video_files': [],
            'config_files': [],
            'expected_results': []
        }
        
        # Add audio files
        audio_files = [
            'simple_test.wav',
            'complex_test.wav',
            'long_test.wav',
            'variations_test.wav'
        ]
        
        for audio_file in audio_files:
            file_path = self.audio_dir / audio_file
            if file_path.exists():
                manifest['audio_files'].append({
                    'name': audio_file,
                    'path': str(file_path),
                    'size': file_path.stat().st_size,
                    'duration': 10.0  # Approximate duration
                })
                
                # Generate expected results
                if audio_file == 'simple_test.wav':
                    expected_path = self.generate_expected_results('simple_test', 2, 800)
                elif audio_file == 'complex_test.wav':
                    expected_path = self.generate_expected_results('complex_test', 5, 1200)
                elif audio_file == 'long_test.wav':
                    expected_path = self.generate_expected_results('long_test', 8, 1000)
                elif audio_file == 'variations_test.wav':
                    expected_path = self.generate_expected_results('variations_test', 6, 900)
                
                manifest['expected_results'].append(str(expected_path))
        
        # Add video files
        video_files = [
            'simple_test.mp4',
            'complex_test.mp4'
        ]
        
        for video_file in video_files:
            file_path = self.video_dir / video_file
            if file_path.exists():
                manifest['video_files'].append({
                    'name': video_file,
                    'path': str(file_path),
                    'size': file_path.stat().st_size,
                    'duration': 10.0
                })
        
        # Add config files
        config_files = [
            'test_config.yaml'
        ]
        
        for config_file in config_files:
            file_path = self.config_dir / config_file
            if file_path.exists():
                manifest['config_files'].append({
                    'name': config_file,
                    'path': str(file_path),
                    'size': file_path.stat().st_size
                })
        
        # Save manifest
        manifest_path = self.output_dir / "test_manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        return manifest_path
    
    def generate_all_test_data(self):
        """Generate all test data"""
        print("Generating test data...")
        
        # Generate audio files
        print("Generating audio files...")
        self.generate_test_audio_simple()
        self.generate_test_audio_complex()
        self.generate_test_audio_long()
        self.generate_test_audio_with_variations()
        
        # Generate video files
        print("Generating video files...")
        self.generate_test_video_simple()
        self.generate_test_video_complex()
        
        # Generate config file
        print("Generating config file...")
        self.generate_test_config()
        
        # Generate expected results
        print("Generating expected results...")
        self.generate_test_manifest()
        
        # Print summary
        manifest = json.loads(open(self.output_dir / "test_manifest.json").read())
        
        print("\nTest data generated successfully!")
        print(f"Output directory: {self.output_dir}")
        print(f"Audio files: {len(manifest['audio_files'])}")
        print(f"Video files: {len(manifest['video_files'])}")
        print(f"Config files: {len(manifest['config_files'])}")
        print(f"Expected results: {len(manifest['expected_results'])}")
        
        # Print file sizes
        total_size = sum(f['size'] for f in manifest['audio_files'] + 
                         manifest['video_files'] + manifest['config_files'])
        print(f"Total size: {total_size / 1024 / 1024:.1f} MB")


def main():
    """Main function"""
    print("=" * 60)
    print("Response Time Calibration - Test Data Generator")
    print("=" * 60)
    
    # Parse command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate test data for Response Time Calibration')
    parser.add_argument('--output-dir', type=str, help='Output directory for test data')
    parser.add_argument('--audio-only', action='store_true', help='Generate only audio files')
    parser.add_argument('--video-only', action='store_true', help='Generate only video files')
    
    args = parser.parse_args()
    
    # Create test data generator
    output_dir = Path(args.output_dir) if args.output_dir else None
    generator = TestDataGenerator(output_dir)
    
    # Generate test data based on options
    if args.audio_only:
        print("Generating audio files only...")
        generator.generate_test_audio_simple()
        generator.generate_test_audio_complex()
        generator.generate_test_audio_long()
        generator.generate_test_audio_with_variations()
        generator.generate_test_config()
        generator.generate_test_manifest()
    elif args.video_only:
        print("Generating video files only...")
        generator.generate_test_video_simple()
        generator.generate_test_video_complex()
        generator.generate_test_config()
        generator.generate_test_manifest()
    else:
        # Generate all test data
        generator.generate_all_test_data()
    
    print("\nTest data generation completed!")


if __name__ == "__main__":
    main()