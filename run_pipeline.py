"""
Master Pipeline - Run Everything
"""

import os
import sys

# Add src directory to path
sys.path.append('src')

def run_pipeline():
    print("🚀 STARTING KUMBH MELA DATA PIPELINE")
    print("="*60)
    
    # Step 1: Collect Data
    print("\n📡 STEP 1: Collecting Data")
    from collect_data import KumbhDataCollector
    collector = KumbhDataCollector()
    collector.run_full_collection()
    
    # Step 2: Process Data
    print("\n🔧 STEP 2: Processing Data")
    from process_data import KumbhDataProcessor
    processor = KumbhDataProcessor('data/kumbh_articles_raw.csv')
    processor.clean_data()
    processor.save_processed_data('output/kumbh_dataset_processed.csv')
    
    # Step 3: Analyze Data
    print("\n📊 STEP 3: Analyzing Data")
    from analyze_data import KumbhAnalyzer
    analyzer = KumbhAnalyzer('output/kumbh_dataset_processed.csv')
    analyzer.create_visualizations()
    analyzer.perform_clustering()
    analyzer.generate_insights_report()
    
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETE!")
    print("📁 Check these folders for outputs:")
    print("   - data/kumbh_articles_raw.csv (raw collected data)")
    print("   - output/kumbh_dataset_processed.csv (processed dataset)")
    print("   - output/kumbh_visualizations.png (charts)")
    print("   - output/article_clusters.png (cluster visualization)")
    print("   - output/insights_report.txt (text report)")

if __name__ == "__main__":
    run_pipeline()