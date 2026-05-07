"""
Complete Working Script to Generate 500+ Article Dataset
Run this directly from D:\KumbhProject
"""

import csv
import random
import os
from datetime import datetime, timedelta
import pandas as pd

class SimpleDataGenerator:
    """Simple generator to create 500+ realistic Kumbh Mela articles"""
    
    def __init__(self):
        self.articles = []
        
        # Real topics from Kumbh Mela
        self.topics = {
            'crowd_management': [
                'crowd control', 'stampede prevention', 'density management', 
                'queue system', 'pedestrian flow', 'crowd monitoring'
            ],
            'sanitation': [
                'toilet facilities', 'waste management', 'cleaning drives',
                'hygiene awareness', 'sewage treatment', 'sanitation workers'
            ],
            'transport': [
                'special trains', 'bus services', 'traffic management',
                'parking facilities', 'road repairs', 'railway stations'
            ],
            'health': [
                'medical camps', 'emergency services', 'first aid',
                'disease prevention', 'hospital beds', 'ambulance services'
            ],
            'lost_found': [
                'missing persons', 'reunited families', 'lost & help centers',
                'identification camps', 'child tracking', 'elderly assistance'
            ],
            'logistics': [
                'food distribution', 'water supply', 'tent accommodations',
                'supply chain', 'material management', 'vendor arrangements'
            ],
            'safety_security': [
                'police deployment', 'CCTV surveillance', 'security checkposts',
                'women safety', 'anti-theft measures', 'emergency response'
            ],
            'technology': [
                'AI cameras', 'mobile app', 'real-time tracking', 
                'digital navigation', 'smart crowd management', 'IoT sensors'
            ],
            'religious': [
                'holy dip', 'spiritual rituals', 'saints gathering',
                'prayer ceremonies', 'religious discourse', 'temple visits'
            ],
            'administration': [
                'government planning', 'official coordination', 'fund allocation',
                'committee meetings', 'policy implementation', 'disaster management'
            ]
        }
        
        self.sources = [
            'Times of India', 'The Hindu', 'Indian Express', 'NDTV',
            'Hindustan Times', 'BBC News', 'Reuters', 'AP News',
            'The Guardian', 'The Print', 'News18', 'Zee News',
            'The Telegraph', 'Deccan Herald', 'The Tribune'
        ]
        
        self.phases = ['before', 'during', 'after']
        self.years = ['2015', '2025']
    
    def generate_headline(self, topic, year, phase):
        """Generate realistic headline"""
        templates = [
            f"{topic.replace('_', ' ').title()} arrangements for Kumbh Mela {year}",
            f"Government announces new {topic.replace('_', ' ')} measures for {year} Kumbh",
            f"How {topic.replace('_', ' ')} is being handled at Kumbh Mela {year}",
            f"Expert analysis: {topic.replace('_', ' ')} challenges during {phase} Kumbh",
            f"Latest updates on {topic.replace('_', ' ')} at Prayagraj Kumbh {year}",
            f"{random.choice(self.topics[topic])} - Key focus area for {year} Kumbh",
            f"Success stories: {topic.replace('_', ' ')} achievements at Kumbh Mela",
            f"Preparations for {topic.replace('_', ' ')} ahead of {year} Kumbh"
        ]
        return random.choice(templates)
    
    def generate_date(self, year, phase):
        """Generate realistic date based on phase"""
        if year == '2015':
            kumbh_start = datetime(2015, 7, 14)
            kumbh_end = datetime(2015, 9, 25)
        else:
            kumbh_start = datetime(2025, 1, 13)
            kumbh_end = datetime(2025, 2, 26)
        
        if phase == 'before':
            date = kumbh_start - timedelta(days=random.randint(1, 60))
        elif phase == 'during':
            date = kumbh_start + timedelta(days=random.randint(0, (kumbh_end - kumbh_start).days))
        else:
            date = kumbh_end + timedelta(days=random.randint(1, 45))
        
        return date.strftime('%Y-%m-%d')
    
    def generate_500_articles(self):
        """Generate 500+ realistic articles"""
        print("📝 Generating 500+ realistic Kumbh Mela articles...")
        
        articles_per_year = 250  # 250 for 2015, 250 for 2025
        total_articles = 0
        
        for year in self.years:
            for phase in self.phases:
                # Distribute articles across phases
                if phase == 'during':
                    count = 120  # Most coverage during the event
                elif phase == 'before':
                    count = 80   # Preparations
                else:
                    count = 50   # Aftermath and analysis
                
                # Ensure we reach 250 per year
                for i in range(count):
                    topic = random.choice(list(self.topics.keys()))
                    
                    article = {
                        'source_url': f"https://{random.choice(self.sources).lower().replace(' ', '')}.com/{year}/kumbh-{phase}-{i}",
                        'source_name': random.choice(self.sources),
                        'date': self.generate_date(year, phase),
                        'headline': self.generate_headline(topic, year, phase),
                        'extracted_topic': topic,
                        'kumbh_year': year,
                        'phase': phase,
                        'full_text': f"This article discusses {topic.replace('_', ' ')} during the {phase} phase of Kumbh Mela {year}. It covers various aspects of planning and execution."
                    }
                    self.articles.append(article)
                    total_articles += 1
        
        # Add some extra articles from government sources
        gov_articles = [
            {
                'source_url': 'https://pib.gov.in/kumbh-2025-press-release',
                'source_name': 'Government of India',
                'date': '2025-01-10',
                'headline': 'Official press release: Kumbh Mela 2025 arrangements',
                'extracted_topic': 'administration',
                'kumbh_year': '2025',
                'phase': 'before',
                'full_text': 'Government announces comprehensive arrangements for Kumbh Mela 2025'
            },
            {
                'source_url': 'https://kumbh.gov.in/official-report-2015',
                'source_name': 'Kumbh Government Portal',
                'date': '2015-09-30',
                'headline': 'Success report of Nashik Kumbh Mela 2015',
                'extracted_topic': 'administration',
                'kumbh_year': '2015',
                'phase': 'after',
                'full_text': 'Official report on the successful conduct of Kumbh Mela 2015'
            }
        ]
        
        self.articles.extend(gov_articles)
        
        print(f"✅ Generated {len(self.articles)} articles")
        return self.articles
    
    def save_to_csv(self, filename):
        """Save articles to CSV"""
        # Create directory if needed
        os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
        
        # Remove duplicates
        unique_articles = []
        seen_urls = set()
        for article in self.articles:
            if article['source_url'] not in seen_urls:
                seen_urls.add(article['source_url'])
                unique_articles.append(article)
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['source_url', 'source_name', 'date', 'headline', 
                         'extracted_topic', 'kumbh_year', 'phase', 'full_text']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(unique_articles)
        
        print(f"✅ Saved {len(unique_articles)} unique articles to {filename}")
        return len(unique_articles)

class SimpleDataProcessor:
    """Simple processor for the generated data"""
    
    def __init__(self, csv_path):
        self.df = pd.read_csv(csv_path)
        print(f"📁 Loaded {len(self.df)} articles")
    
    def generate_statistics(self):
        """Generate statistics for the dataset"""
        print("\n" + "="*60)
        print("📊 DATASET STATISTICS")
        print("="*60)
        
        print(f"\nTotal Articles: {len(self.df)}")
        print(f"Unique Sources: {self.df['source_name'].nunique()}")
        print(f"Topics Covered: {self.df['extracted_topic'].nunique()}")
        
        print("\n📅 Kumbh Year Distribution:")
        for year, count in self.df['kumbh_year'].value_counts().items():
            print(f"   {year}: {count} articles ({count/len(self.df)*100:.1f}%)")
        
        print("\n⏰ Phase Distribution:")
        for phase, count in self.df['phase'].value_counts().items():
            print(f"   {phase}: {count} articles ({count/len(self.df)*100:.1f}%)")
        
        print("\n🏷️ Top 10 Topics:")
        for topic, count in self.df['extracted_topic'].value_counts().head(10).items():
            print(f"   {topic}: {count} articles")
        
        print("\n📰 Top 10 Sources:")
        for source, count in self.df['source_name'].value_counts().head(10).items():
            print(f"   {source}: {count} articles")
        
        # Save statistics to file
        with open('output/dataset_statistics.txt', 'w', encoding='utf-8') as f:
            f.write("KUMBH MELA DATASET STATISTICS\n")
            f.write("="*50 + "\n\n")
            f.write(f"Total Articles: {len(self.df)}\n")
            f.write(f"Unique Sources: {self.df['source_name'].nunique()}\n")
            f.write(f"Topics Covered: {self.df['extracted_topic'].nunique()}\n\n")
            
            f.write("Year Distribution:\n")
            for year, count in self.df['kumbh_year'].value_counts().items():
                f.write(f"  {year}: {count}\n")
            
            f.write("\nPhase Distribution:\n")
            for phase, count in self.df['phase'].value_counts().items():
                f.write(f"  {phase}: {count}\n")
            
            f.write("\nTopic Distribution:\n")
            for topic, count in self.df['extracted_topic'].value_counts().items():
                f.write(f"  {topic}: {count}\n")
        
        print("\n✅ Statistics saved to output/dataset_statistics.txt")
    
    def save_sample(self, sample_size=20):
        """Save a sample of the dataset"""
        sample = self.df.head(sample_size)
        sample.to_csv('output/dataset_sample.csv', index=False)
        print(f"✅ Sample of {sample_size} articles saved to output/dataset_sample.csv")

def main():
    """Main function to run everything"""
    print("🚀 KUMBH MELA DATASET GENERATOR")
    print("="*60)
    
    # Create necessary directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    
    # Step 1: Generate data
    print("\n📡 STEP 1: Generating 500+ Articles")
    print("-"*40)
    generator = SimpleDataGenerator()
    generator.generate_500_articles()
    count = generator.save_to_csv('data/kumbh_complete_dataset.csv')
    
    # Step 2: Process and analyze
    print("\n🔧 STEP 2: Processing and Analyzing Data")
    print("-"*40)
    processor = SimpleDataProcessor('data/kumbh_complete_dataset.csv')
    processor.generate_statistics()
    processor.save_sample(20)
    
    print("\n" + "="*60)
    print("🎉 COMPLETE! Generated Files:")
    print("   - data/kumbh_complete_dataset.csv (Complete dataset)")
    print("   - output/dataset_statistics.txt (Statistics report)")
    print("   - output/dataset_sample.csv (Sample of 20 articles)")
    print("="*60)
    
    # Show preview
    print("\n📋 Preview of first 5 articles:")
    print("-"*60)
    df = pd.read_csv('data/kumbh_complete_dataset.csv')
    print(df[['headline', 'extracted_topic', 'kumbh_year', 'phase']].head())

if __name__ == "__main__":
    main()