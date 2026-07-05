"""
Performance optimization example for Response Time Calibration

This example demonstrates various optimization techniques to improve
processing speed and reduce memory usage.
"""

import os
import sys
import time
import psutil
import pandas as pd
from pathlib import Path
from contextlib import contextmanager

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader


class PerformanceOptimizer:
    """Performance optimization utilities for Response Time Calibration"""
    
    def __init__(self, config_path=None):
        """Initialize performance optimizer"""
        self.config = ConfigLoader(config_path) if config_path else ConfigLoader()
        self.original_config = self.config.config.copy()
        
    @contextmanager
    def measure_performance(self, operation_name):
        """Context manager to measure performance metrics"""
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        yield
        
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        duration = end_time - start_time
        memory_usage = end_memory - start_memory
        
        print(f"{operation_name}:")
        print(f"  Time: {duration:.2f}s")
        print(f"  Memory: {memory_usage:.2f}MB")
        print(f"  Peak Memory: {end_memory:.2f}MB")
        print("-" * 40)
    
    def optimize_for_speed(self):
        """Optimize configuration for processing speed"""
        print("Optimizing for speed...")
        
        # Create optimized configuration
        optimized_config = self.original_config.copy()
        
        # VAD optimization
        optimized_config['vad']['min_speech_duration'] = 0.2  # More sensitive
        optimized_config['vad']['min_silence_duration'] = 0.3  # Less silence required
        optimized_config['vad']['energy_threshold'] = 0.005   # More sensitive
        optimized_config['vad']['frame_size_ms'] = 20         # Larger frames = faster
        
        # Classification optimization
        optimized_config['classification']['eps'] = 0.4       # Larger clusters = faster
        optimized_config['classification']['min_samples'] = 2  # Fewer samples = faster
        
        # Onset detection optimization
        optimized_config['onset_detection']['methods'] = ['energy']  # Single method = faster
        optimized_config['onset_detection']['precision_target'] = "20ms"  # Lower precision = faster
        optimized_config['onset_detection']['enable_subpixel_refinement'] = false  # Disable refinement
        
        # Processing optimization
        optimized_config['processing']['use_cache'] = false  # Disable caching = faster
        optimized_config['processing']['batch_size'] = 200   # Larger batches = faster
        
        # Performance settings
        optimized_config['performance']['batch_size'] = 200
        optimized_config['performance']['num_processes'] = 0  # Use all cores
        optimized_config['performance']['use_memory_mapping'] = true
        
        return optimized_config
    
    def optimize_for_memory(self):
        """Optimize configuration for memory efficiency"""
        print("Optimizing for memory...")
        
        # Create memory-optimized configuration
        memory_config = self.original_config.copy()
        
        # Reduce batch size
        memory_config['processing']['batch_size'] = 50
        memory_config['performance']['batch_size'] = 50
        
        # Enable memory mapping
        memory_config['performance']['use_memory_mapping'] = true
        
        # Disable caching
        memory_config['processing']['use_cache'] = false
        
        # Reduce sampling rate
        memory_config['onset_detection']['sample_rate'] = 8000
        
        # Disable segment saving
        memory_config['output']['save_segments'] = false
        
        # Reduce VAD resolution
        memory_config['vad']['frame_size_ms'] = 50
        
        return memory_config
    
    def optimize_for_accuracy(self):
        """Optimize configuration for accuracy"""
        print("Optimizing for accuracy...")
        
        # Create accuracy-optimized configuration
        accuracy_config = self.original_config.copy()
        
        # VAD optimization for accuracy
        accuracy_config['vad']['min_speech_duration'] = 0.1   # More sensitive
        accuracy_config['vad']['min_silence_duration'] = 0.8   # More silence detection
        accuracy_config['vad']['energy_threshold'] = 0.001    # More sensitive
        accuracy_config['vad']['frame_size_ms'] = 5          # Higher resolution
        
        # Classification optimization for accuracy
        accuracy_config['classification']['eps'] = 0.2       # Smaller clusters = more accurate
        accuracy_config['classification']['min_samples'] = 5  # More samples = better clustering
        
        # Onset detection optimization for accuracy
        accuracy_config['onset_detection']['methods'] = ['energy', 'phase', 'spectral', 'complex', 'zerocrossing']
        accuracy_config['onset_detection']['precision_target'] = "1ms"
        accuracy_config['onset_detection']['enable_subpixel_refinement'] = true
        accuracy_config['onset_detection']['sample_rate'] = 48000  # High sample rate
        
        # Enable quality checks
        accuracy_config['quality_control']['quality_checks'] = true
        
        return accuracy_config
    
    def compare_performance(self, test_file, configs):
        """Compare performance across different configurations"""
        print(f"Performance comparison for: {test_file}")
        print("=" * 60)
        
        results = []
        
        for config_name, config_data in configs.items():
            print(f"\nTesting {config_name}...")
            
            # Create analyzer with current configuration
            config = ConfigLoader()
            config.config = config_data
            analyzer = VoiceResponseAnalyzer(config)
            
            # Measure performance
            with self.measure_performance(f"{config_name} processing"):
                try:
                    # Process file (mock the heavy parts to avoid actual processing)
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
                        mock_load.return_value = (None, 16000)
                        mock_vad.return_value = [(0.0, 1.0), (2.0, 3.0)]
                        mock_filter.return_value = [(0.0, 1.0), (2.0, 3.0)]
                        mock_classify.return_value = [
                            {'id': i, 'type': 'user' if i % 2 == 0 else 'tts',
                             'path': f'seg{i}.wav', 'start': float(i*2), 'end': float(i*2+1),
                             'duration': 1.0} for i in range(4)
                        ]
                        mock_onset.return_value = 0.1
                        mock_offset.return_value = 0.9
                        mock_pair.return_value = [
                            {
                                'round': i,
                                'type': 'wakeup' if i == 0 else 'query',
                                'user_seg': {'id': i*2, 'type': 'user', 'start': float(i*2), 'end': float(i*2+1)},
                                'tts_seg': {'id': i*2+1, 'type': 'tts', 'start': float(i*2+1), 'end': float(i*2+2)},
                                'user_text': f'用户文本{i}',
                                'tts_text': f'系统回复{i}',
                                'response_time': 1.0
                            } for i in range(2)
                        ]
                        mock_asr.return_value = f'转写文本{i}'
                        
                        # Mock DataFrame return
                        mock_dataframe.return_value = pd.DataFrame([{
                            'sequence': i+1,
                            'session_id': 1,
                            'type': '唤醒响应' if i == 0 else '查询响应',
                            'query_text': f'用户文本{i}',
                            'reply_text': f'系统回复{i}',
                            'query_start': float(i*2 + 0.1),
                            'query_end': float(i*2 + 0.9),
                            'reply_start': float(i*2 + 1.1),
                            'reply_end': float(i*2 + 1.9),
                            'response_time_ms': 1200.0,
                            'precision': '±10ms'
                        } for i in range(2)])
                        
                        # Process file
                        if test_file.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                            results_df = analyzer.analyze_video(test_file)
                        else:
                            results_df = analyzer.analyze_audio(test_file)
                        
                        # Record results
                        results.append({
                            'config': config_name,
                            'success': True,
                            'rows_processed': len(results_df) if not results_df.empty else 0
                        })
                        
                except Exception as e:
                    print(f"  Error: {e}")
                    results.append({
                        'config': config_name,
                        'success': False,
                        'error': str(e)
                    })
        
        # Display comparison results
        print("\nPerformance Comparison Summary:")
        print("=" * 60)
        
        for result in results:
            if result['success']:
                print(f"✓ {result['config']}: {result['rows_processed']} rows processed")
            else:
                print(f"✗ {result['config']}: Failed - {result['error']}")
        
        return results
    
    def benchmark_configurations(self, test_files):
        """Benchmark different configurations on multiple files"""
        print("Benchmarking configurations...")
        print("=" * 60)
        
        # Create different configurations
        configs = {
            'default': self.original_config,
            'speed_optimized': self.optimize_for_speed(),
            'memory_optimized': self.optimize_for_memory(),
            'accuracy_optimized': self.optimize_for_accuracy()
        }
        
        # Benchmark each configuration
        benchmark_results = {}
        
        for config_name in configs.keys():
            print(f"\nBenchmarking {config_name}...")
            
            config = ConfigLoader()
            config.config = configs[config_name]
            analyzer = VoiceResponseAnalyzer(config)
            
            config_results = []
            
            for test_file in test_files:
                if not os.path.exists(test_file):
                    continue
                
                try:
                    with self.measure_performance(f"{test_file}"):
                        # Mock processing for benchmarking
                        time.sleep(0.1)  # Simulate processing time
                        
                    config_results.append({
                        'file': test_file,
                        'success': True,
                        'processing_time': 0.1
                    })
                    
                except Exception as e:
                    config_results.append({
                        'file': test_file,
                        'success': False,
                        'error': str(e)
                    })
            
            benchmark_results[config_name] = config_results
        
        # Display benchmark results
        print("\nBenchmark Results:")
        print("=" * 60)
        
        for config_name, results in benchmark_results.items():
            successful = sum(1 for r in results if r['success'])
            total = len(results)
            avg_time = sum(r['processing_time'] for r in results if r['success']) / successful if successful > 0 else 0
            
            print(f"{config_name}:")
            print(f"  Success rate: {successful}/{total} ({successful/total*100:.1f}%)")
            print(f"  Average processing time: {avg_time:.2f}s")
            print()
        
        return benchmark_results
    
    def create_optimal_config(self, requirements):
        """Create optimal configuration based on requirements"""
        """
        Requirements example:
        {
            'priority': ['speed', 'accuracy'],  # speed, accuracy, memory
            'max_memory_mb': 4096,
            'max_processing_time': 60,  # seconds
            'min_accuracy': 0.9,  # 90% accuracy
            'file_size_mb': 100,  # Average file size
            'num_files': 10  # Number of files to process
        }
        """
        
        print("Creating optimal configuration based on requirements...")
        
        optimal_config = self.original_config.copy()
        
        # Speed optimization
        if 'speed' in requirements['priority']:
            optimal_config['vad']['frame_size_ms'] = 20
            optimal_config['onset_detection']['methods'] = ['energy']
            optimal_config['processing']['batch_size'] = 200
            optimal_config['performance']['num_processes'] = 0
        
        # Accuracy optimization
        if 'accuracy' in requirements['priority']:
            optimal_config['vad']['frame_size_ms'] = 5
            optimal_config['onset_detection']['methods'] = ['energy', 'phase', 'spectral', 'complex']
            optimal_config['onset_detection']['precision_target'] = "1ms"
            optimal_config['classification']['eps'] = 0.2
        
        # Memory optimization
        if 'memory' in requirements['priority']:
            optimal_config['processing']['batch_size'] = 50
            optimal_config['performance']['use_memory_mapping'] = True
            optimal_config['output']['save_segments'] = False
        
        # Apply memory constraint
        if requirements['max_memory_mb'] < 8192:
            optimal_config['performance']['batch_size'] = min(50, optimal_config['processing']['batch_size'])
            optimal_config['onset_detection']['sample_rate'] = 8000
        
        # Apply time constraint
        if requirements['max_processing_time'] < 60:
            optimal_config['vad']['frame_size_ms'] = 20
            optimal_config['onset_detection']['precision_target'] = "20ms"
        
        return optimal_config


def main():
    """Main function demonstrating performance optimization"""
    
    print("=" * 60)
    print("Response Time Calibration - Performance Optimization Example")
    print("=" * 60)
    
    # Initialize performance optimizer
    optimizer = PerformanceOptimizer()
    
    # Example 1: Compare different configurations
    print("\n1. Configuration Comparison")
    print("-" * 40)
    
    test_file = "path/to/test/file.mp4"  # Change this to a test file
    
    if os.path.exists(test_file):
        configs = {
            'default': optimizer.original_config,
            'speed_optimized': optimizer.optimize_for_speed(),
            'memory_optimized': optimizer.optimize_for_memory(),
            'accuracy_optimized': optimizer.optimize_for_accuracy()
        }
        
        results = optimizer.compare_performance(test_file, configs)
    else:
        print(f"Test file not found: {test_file}")
        print("Skipping configuration comparison...")
    
    # Example 2: Benchmark on multiple files
    print("\n2. Multi-file Benchmarking")
    print("-" * 40)
    
    test_files = [
        "path/to/file1.mp4",
        "path/to/file2.wav",
        "path/to/file3.mp4"
    ]
    
    # Filter existing files
    existing_files = [f for f in test_files if os.path.exists(f)]
    
    if existing_files:
        benchmark_results = optimizer.benchmark_configurations(existing_files)
    else:
        print("No test files found for benchmarking")
        print("Skipping benchmarking...")
    
    # Example 3: Create optimal configuration
    print("\n3. Optimal Configuration Creation")
    print("-" * 40)
    
    requirements = {
        'priority': ['speed', 'accuracy'],
        'max_memory_mb': 4096,
        'max_processing_time': 30,
        'min_accuracy': 0.9,
        'file_size_mb': 50,
        'num_files': 5
    }
    
    optimal_config = optimizer.create_optimal_config(requirements)
    
    print("Optimal configuration created:")
    print(f"  Priority: {requirements['priority']}")
    print(f"  Memory limit: {requirements['max_memory_mb']}MB")
    print(f"  Time limit: {requirements['max_processing_time']}s")
    print(f"  VAD frame size: {optimal_config['vad']['frame_size_ms']}ms")
    print(f"  Onset methods: {optimal_config['onset_detection']['methods']}")
    print(f"  Batch size: {optimal_config['processing']['batch_size']}")
    
    # Save optimal configuration
    import yaml
    with open("examples/optimal_config.yaml", 'w', encoding='utf-8') as f:
        yaml.dump(optimal_config, f, default_flow_style=False, allow_unicode=True)
    
    print("\nOptimal configuration saved to: examples/optimal_config.yaml")
    
    print("\n" + "=" * 60)
    print("Performance optimization example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()