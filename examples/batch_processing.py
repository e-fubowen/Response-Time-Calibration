"""
Batch processing example for Response Time Calibration

This example demonstrates how to process multiple video/audio files
in batches and generate comprehensive analysis reports.
"""

import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import logging

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader
from utils.logger import logger


class BatchProcessor:
    """Batch processor for multiple video/audio files"""
    
    def __init__(self, config_path=None):
        """Initialize batch processor"""
        self.config = ConfigLoader(config_path) if config_path else ConfigLoader()
        self.analyzer = VoiceResponseAnalyzer(self.config)
        self.results = []
        self.failed_files = []
        
        # Setup logging
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging for batch processing"""
        log_file = f"batch_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        # Configure logger
        logger.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add formatter to handlers
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        self.log_file = log_file
    
    def process_file(self, file_path, output_dir):
        """Process a single file"""
        try:
            logger.info(f"Processing file: {file_path}")
            
            # Create output directory for this file
            file_name = Path(file_path).stem
            file_output_dir = Path(output_dir) / file_name
            file_output_dir.mkdir(parents=True, exist_ok=True)
            
            # Analyze file
            if file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                results = self.analyzer.analyze_video(str(file_path))
            elif file_path.lower().endswith(('.wav', '.mp3', '.flac', '.m4a')):
                results = self.analyzer.analyze_audio(str(file_path))
            else:
                logger.warning(f"Unsupported file format: {file_path}")
                return None
            
            if results.empty:
                logger.warning(f"No interactions found in: {file_path}")
                return None
            
            # Save results
            output_csv = file_output_dir / "response_times.csv"
            results.to_csv(output_csv, index=False, encoding='utf-8-sig')
            logger.info(f"Results saved to: {output_csv}")
            
            # Generate statistics
            stats = self.analyzer.generate_statistics(results)
            
            # Create result record
            result_record = {
                'file_name': file_name,
                'file_path': file_path,
                'file_size': os.path.getsize(file_path),
                'total_interactions': stats['total_interactions'],
                'wakeup_responses': stats['wakeup_responses'],
                'query_responses': stats['query_responses'],
                'average_response_time': stats['average_response_time'],
                'median_response_time': stats['median_response_time'],
                'min_response_time': results['response_time_ms'].min(),
                'max_response_time': results['response_time_ms'].max(),
                'unique_sessions': stats['unique_sessions'],
                'output_csv': str(output_csv),
                'processing_time': None,  # Will be added later
                'status': 'success'
            }
            
            logger.info(f"Processing completed: {file_path}")
            return result_record
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            self.failed_files.append({
                'file_path': file_path,
                'error': str(e)
            })
            return None
    
    def process_directory(self, input_dir, output_dir, extensions=None):
        """Process all files in a directory"""
        if extensions is None:
            extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wav', '.mp3', '.flac', '.m4a']
        
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if not input_path.exists():
            logger.error(f"Input directory not found: {input_dir}")
            return
        
        # Create output directory
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Find all files with specified extensions
        file_paths = []
        for ext in extensions:
            file_paths.extend(input_path.glob(f"*{ext}"))
            file_paths.extend(input_path.glob(f"*{ext.upper()}"))
        
        if not file_paths:
            logger.warning(f"No files found in {input_dir} with extensions: {extensions}")
            return
        
        logger.info(f"Found {len(file_paths)} files to process")
        
        # Process each file
        start_time = datetime.now()
        
        for i, file_path in enumerate(file_paths, 1):
            logger.info(f"Processing file {i}/{len(file_paths)}: {file_path}")
            
            result = self.process_file(str(file_path), str(output_path))
            if result:
                result['processing_time'] = (datetime.now() - start_time).total_seconds()
                self.results.append(result)
        
        # Generate summary report
        self.generate_summary_report(str(output_path))
        
        total_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"Batch processing completed in {total_time:.2f} seconds")
        logger.info(f"Successfully processed: {len(self.results)} files")
        logger.info(f"Failed to process: {len(self.failed_files)} files")
    
    def generate_summary_report(self, output_dir):
        """Generate comprehensive summary report"""
        if not self.results:
            logger.warning("No results to summarize")
            return
        
        # Create summary DataFrame
        summary_df = pd.DataFrame(self.results)
        
        # Calculate overall statistics
        total_files = len(self.results) + len(self.failed_files)
        success_rate = len(self.results) / total_files * 100 if total_files > 0 else 0
        
        overall_stats = {
            'total_files_processed': total_files,
            'successful_files': len(self.results),
            'failed_files': len(self.failed_files),
            'success_rate': success_rate,
            'total_interactions': summary_df['total_interactions'].sum(),
            'total_wakeup_responses': summary_df['wakeup_responses'].sum(),
            'total_query_responses': summary_df['query_responses'].sum(),
            'overall_average_response_time': summary_df['average_response_time'].mean(),
            'overall_median_response_time': summary_df['median_response_time'].mean(),
            'total_processing_time': summary_df['processing_time'].sum(),
            'average_processing_time_per_file': summary_df['processing_time'].mean()
        }
        
        # Save summary report
        summary_csv = Path(output_dir) / "batch_summary.csv"
        summary_df.to_csv(summary_csv, index=False, encoding='utf-8-sig')
        
        # Save overall statistics
        stats_csv = Path(output_dir) / "batch_statistics.csv"
        pd.DataFrame([overall_stats]).to_csv(stats_csv, index=False, encoding='utf-8-sig')
        
        # Save failed files report
        if self.failed_files:
            failed_df = pd.DataFrame(self.failed_files)
            failed_csv = Path(output_dir) / "failed_files.csv"
            failed_df.to_csv(failed_csv, index=False, encoding='utf-8-sig')
        
        # Log summary
        logger.info("=" * 60)
        logger.info("BATCH PROCESSING SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total files: {total_files}")
        logger.info(f"Successfully processed: {len(self.results)}")
        logger.info(f"Failed files: {len(self.failed_files)}")
        logger.info(f"Success rate: {success_rate:.1f}%")
        logger.info(f"Total interactions found: {overall_stats['total_interactions']}")
        logger.info(f"Average response time: {overall_stats['overall_average_response_time']:.1f}ms")
        logger.info(f"Total processing time: {overall_stats['total_processing_time']:.2f}s")
        
        # Show files with best and worst performance
        if not summary_df.empty:
            best_performance = summary_df.loc[summary_df['average_response_time'].idxmin()]
            worst_performance = summary_df.loc[summary_df['average_response_time'].idxmax()]
            
            logger.info(f"Best performance: {best_performance['file_name']} - {best_performance['average_response_time']:.1f}ms")
            logger.info(f"Worst performance: {worst_performance['file_name']} - {worst_performance['average_response_time']:.1f}ms")
        
        logger.info("=" * 60)
        
        return {
            'summary_csv': str(summary_csv),
            'statistics_csv': str(stats_csv),
            'failed_csv': str(Path(output_dir) / "failed_files.csv") if self.failed_files else None,
            'overall_stats': overall_stats
        }


def main():
    """Main function demonstrating batch processing"""
    
    print("=" * 60)
    print("Response Time Calibration - Batch Processing Example")
    print("=" * 60)
    
    # Configuration
    input_directory = "path/to/your/files"  # Change this to your input directory
    output_directory = "batch_results"       # Output directory
    config_file = "config/default.yaml"      # Configuration file
    
    # Create batch processor
    processor = BatchProcessor(config_file)
    
    # Check if input directory exists
    if not os.path.exists(input_directory):
        print(f"Input directory not found: {input_directory}")
        print("Please update the input_directory variable in the script.")
        return
    
    print(f"Input directory: {input_directory}")
    print(f"Output directory: {output_directory}")
    print(f"Configuration: {config_file}")
    
    # Process files
    try:
        processor.process_directory(input_directory, output_directory)
        
        print("\n" + "=" * 60)
        print("Batch processing completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error during batch processing: {e}")
        logger.error(f"Batch processing failed: {e}")


if __name__ == "__main__":
    main()