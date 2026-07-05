"""
Basic usage example for Response Time Calibration

This example demonstrates how to use the Response Time Calibration tool
to analyze video files and calculate response times.
"""

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader


def main():
    """Main function demonstrating basic usage"""
    
    print("=" * 60)
    print("Response Time Calibration - Basic Usage Example")
    print("=" * 60)
    
    # Create analyzer with default configuration
    analyzer = VoiceResponseAnalyzer()
    
    # Example 1: Analyze a video file
    print("\n1. Analyzing video file...")
    video_path = "path/to/your/video.mp4"
    
    if os.path.exists(video_path):
        try:
            results = analyzer.analyze_video(video_path)
            
            if not results.empty:
                print(f"✓ Analysis completed successfully!")
                print(f"  - Total interactions found: {len(results)}")
                print(f"  - Average response time: {results['response_time_ms'].mean():.1f}ms")
                print(f"  - Response time range: {results['response_time_ms'].min():.1f}ms - {results['response_time_ms'].max():.1f}ms")
                
                # Show sample results
                print("\nSample results:")
                print(results.head().to_string(index=False))
                
                # Save results
                output_csv = "response_times_basic.csv"
                results.to_csv(output_csv, index=False, encoding='utf-8-sig')
                print(f"\n✓ Results saved to: {output_csv}")
            else:
                print("⚠ No interactions found in the video")
                
        except Exception as e:
            print(f"✗ Error analyzing video: {e}")
    else:
        print(f"⚠ Video file not found: {video_path}")
        print("  Skipping video analysis...")
    
    # Example 2: Analyze an audio file
    print("\n2. Analyzing audio file...")
    audio_path = "path/to/your/audio.wav"
    
    if os.path.exists(audio_path):
        try:
            results = analyzer.analyze_audio(audio_path)
            
            if not results.empty:
                print(f"✓ Analysis completed successfully!")
                print(f"  - Total interactions found: {len(results)}")
                print(f"  - Average response time: {results['response_time_ms'].mean():.1f}ms")
                
                # Save results
                output_csv = "response_times_audio.csv"
                results.to_csv(output_csv, index=False, encoding='utf-8-sig')
                print(f"✓ Results saved to: {output_csv}")
            else:
                print("⚠ No interactions found in the audio")
                
        except Exception as e:
            print(f"✗ Error analyzing audio: {e}")
    else:
        print(f"⚠ Audio file not found: {audio_path}")
        print("  Skipping audio analysis...")
    
    # Example 3: Use custom configuration
    print("\n3. Using custom configuration...")
    config_path = "config/custom_config.yaml"
    
    if os.path.exists(config_path):
        try:
            # Load custom configuration
            config = ConfigLoader(config_path)
            custom_analyzer = VoiceResponseAnalyzer(config)
            
            print("✓ Custom configuration loaded successfully!")
            print(f"  - VAD model: {config.get('vad', {}).get('model', 'unknown')}")
            print(f"  - ASR model: {config.get('asr', {}).get('model', 'unknown')}")
            print(f"  - Output precision: {config.get('output', {}).get('precision_display', 'unknown')}")
            
        except Exception as e:
            print(f"✗ Error loading custom configuration: {e}")
    else:
        print(f"⚠ Custom configuration file not found: {config_path}")
        print("  Using default configuration...")
    
    # Example 4: Generate statistics
    print("\n4. Generating statistics...")
    
    # Create sample results for demonstration
    sample_results = [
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
    ]
    
    try:
        # Convert to DataFrame
        import pandas as pd
        results_df = pd.DataFrame(sample_results)
        
        # Generate statistics
        stats = analyzer.generate_statistics(results_df)
        
        print("✓ Statistics generated successfully!")
        print(f"  - Total interactions: {stats['total_interactions']}")
        print(f"  - Wakeup responses: {stats['wakeup_responses']}")
        print(f"  - Query responses: {stats['query_responses']}")
        print(f"  - Average response time: {stats['average_response_time']:.1f}ms")
        print(f"  - Median response time: {stats['median_response_time']:.1f}ms")
        print(f"  - Unique sessions: {stats['unique_sessions']}")
        
    except Exception as e:
        print(f"✗ Error generating statistics: {e}")
    
    print("\n" + "=" * 60)
    print("Basic usage example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()