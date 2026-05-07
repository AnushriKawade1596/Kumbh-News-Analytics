"""
AI Analysis on 502 Kumbh Mela Articles - FIXED VERSION
No interactive plots, saves everything to files
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend (no popup windows)
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

# Set style for better plots
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

print("📁 Loading dataset...")
df = pd.read_csv('data/kumbh_complete_dataset.csv')
print(f"✅ Loaded {len(df)} articles")

# Create text for clustering
df['text_for_ai'] = df['headline'].fillna('') + ' ' + df['extracted_topic'].fillna('') + ' ' + df['phase'].fillna('')

print("\n" + "="*60)
print("🤖 AI ANALYSIS ON 502 KUMBH ARTICLES")
print("="*60)

# 1. TF-IDF Vectorization
print("\n📊 Step 1: Creating TF-IDF features...")
vectorizer = TfidfVectorizer(max_features=100, stop_words='english', max_df=0.8)
tfidf_matrix = vectorizer.fit_transform(df['text_for_ai'])
print(f"   Created {tfidf_matrix.shape[1]} features from {tfidf_matrix.shape[0]} articles")

# 2. Find optimal number of clusters (without showing plot)
print("\n🎯 Step 2: Finding optimal clusters (this may take 10-15 seconds)...")
inertias = []
k_range = range(2, 11)
for k in k_range:
    print(f"   Testing k={k}...")
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10, verbose=0)
    kmeans.fit(tfidf_matrix)
    inertias.append(kmeans.inertia_)

# Save elbow curve plot
print("   Saving elbow curve...")
plt.figure(figsize=(10, 6))
plt.plot(k_range, inertias, 'bo-', linewidth=2, markersize=8)
plt.xlabel('Number of Clusters (k)', fontsize=12)
plt.ylabel('Inertia', fontsize=12)
plt.title('Elbow Method for Optimal Clusters', fontsize=14)
plt.grid(True, alpha=0.3)
plt.savefig('output/elbow_curve.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✅ Elbow curve saved to output/elbow_curve.png")

# Choose optimal k (based on elbow, let's use 5)
optimal_k = 5
print(f"   Using {optimal_k} clusters for analysis")

# 3. Perform clustering
print(f"\n🔬 Step 3: Performing K-Means clustering with k={optimal_k}...")
kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10, verbose=0)
df['cluster'] = kmeans.fit_predict(tfidf_matrix)
print(f"   ✅ Clustering complete!")

# 4. Analyze clusters
print("\n📊 Step 4: Analyzing clusters...")
feature_names = vectorizer.get_feature_names_out()

cluster_analysis = []
for i in range(optimal_k):
    cluster_articles = df[df['cluster'] == i]
    size = len(cluster_articles)
    print(f"\n   Cluster {i}: {size} articles ({size/len(df)*100:.1f}%)")
    
    # Top keywords
    center = kmeans.cluster_centers_[i]
    top_indices = center.argsort()[-10:][::-1]
    top_keywords = [feature_names[idx] for idx in top_indices]
    print(f"      Top keywords: {', '.join(top_keywords[:5])}")
    
    # Dominant topic
    dominant_topic = cluster_articles['extracted_topic'].mode()[0] if len(cluster_articles) > 0 else 'unknown'
    print(f"      Dominant topic: {dominant_topic}")
    
    cluster_analysis.append({
        'cluster': i,
        'size': size,
        'dominant_topic': dominant_topic,
        'top_keywords': top_keywords[:5]
    })

# 5. Visualize clusters with PCA
print("\n🎨 Step 5: Visualizing clusters...")
pca = PCA(n_components=2, random_state=42)
coords = pca.fit_transform(tfidf_matrix.toarray())

plt.figure(figsize=(12, 8))
scatter = plt.scatter(coords[:, 0], coords[:, 1], c=df['cluster'], 
                      cmap='tab10', s=50, alpha=0.6)
plt.colorbar(scatter, label='Cluster')
plt.xlabel('PCA Component 1', fontsize=12)
plt.ylabel('PCA Component 2', fontsize=12)
plt.title(f'Article Clusters Visualization (k={optimal_k})', fontsize=14)
plt.savefig('output/cluster_visualization.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✅ Cluster visualization saved to output/cluster_visualization.png")

# 6. Create comprehensive visualizations
print("\n📈 Step 6: Creating comprehensive visualizations...")
fig = plt.figure(figsize=(16, 12))

# 6.1 Topics by Cluster
ax1 = plt.subplot(3, 3, 1)
topic_cluster = pd.crosstab(df['extracted_topic'], df['cluster'])
topic_cluster.T.plot(kind='barh', stacked=True, ax=ax1, legend=False)
ax1.set_xlabel('Number of Articles')
ax1.set_title('Topic Distribution Across Clusters')
ax1.set_xlim(0, topic_cluster.sum().max() + 10)

# Add legend
handles, labels = ax1.get_legend_handles_labels()
if handles:
    ax1.legend(handles, labels, loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8)

# 6.2 Phase Distribution by Cluster
ax2 = plt.subplot(3, 3, 2)
phase_cluster = pd.crosstab(df['phase'], df['cluster'])
phase_cluster.T.plot(kind='bar', ax=ax2)
ax2.set_xlabel('Cluster')
ax2.set_ylabel('Number of Articles')
ax2.set_title('Phase Distribution by Cluster')
ax2.legend(title='Phase', loc='best')
ax2.tick_params(axis='x', rotation=0)

# 6.3 Year Distribution
ax3 = plt.subplot(3, 3, 3)
year_counts = df['kumbh_year'].value_counts()
colors = ['#e74c3c', '#3498db']
bars = ax3.bar(year_counts.index, year_counts.values, color=colors)
ax3.set_xlabel('Kumbh Year')
ax3.set_ylabel('Number of Articles')
ax3.set_title('Articles by Kumbh Year')
for bar, v in zip(bars, year_counts.values):
    ax3.text(bar.get_x() + bar.get_width()/2, v + 5, str(v), ha='center')

# 6.4 Phase Distribution Pie
ax4 = plt.subplot(3, 3, 4)
phase_counts = df['phase'].value_counts()
colors_pie = ['#3498db', '#2ecc71', '#e74c3c']
ax4.pie(phase_counts.values, labels=phase_counts.index, autopct='%1.1f%%', colors=colors_pie)
ax4.set_title('Articles by Timeline Phase')

# 6.5 Top Topics Bar Chart
ax5 = plt.subplot(3, 3, 5)
topic_counts = df['extracted_topic'].value_counts().head(10)
ax5.barh(range(len(topic_counts)), topic_counts.values, color='teal')
ax5.set_yticks(range(len(topic_counts)))
ax5.set_yticklabels(topic_counts.index)
ax5.set_xlabel('Number of Articles')
ax5.set_title('Top 10 Topics Coverage')

# 6.6 Phase by Topic Heatmap
ax6 = plt.subplot(3, 3, 6)
phase_topic = pd.crosstab(df['phase'], df['extracted_topic'])
sns.heatmap(phase_topic, annot=True, fmt='d', cmap='YlOrRd', ax=ax6, cbar_kws={'label': 'Count'})
ax6.set_title('Phase vs Topic Heatmap')
ax6.set_xticklabels(ax6.get_xticklabels(), rotation=45, ha='right')

# 6.7 Topics by Year
ax7 = plt.subplot(3, 3, 7)
topic_year = pd.crosstab(df['extracted_topic'], df['kumbh_year'])
topic_year_top = topic_year.sum(axis=1).sort_values(ascending=False).head(8)
topic_year_top = topic_year.loc[topic_year_top.index]
topic_year_top.plot(kind='barh', ax=ax7)
ax7.set_xlabel('Number of Articles')
ax7.set_title('Topics by Kumbh Year')
ax7.legend(title='Year')

# 6.8 Source Distribution
ax8 = plt.subplot(3, 3, 8)
source_counts = df['source_name'].value_counts().head(10)
ax8.barh(range(len(source_counts)), source_counts.values, color='coral')
ax8.set_yticks(range(len(source_counts)))
ax8.set_yticklabels(source_counts.index, fontsize=8)
ax8.set_xlabel('Number of Articles')
ax8.set_title('Top 10 News Sources')

# 6.9 Summary Statistics
ax9 = plt.subplot(3, 3, 9)
ax9.axis('off')
summary_text = f"""
📊 DATASET SUMMARY

Total Articles: {len(df)}
Unique Sources: {df['source_name'].nunique()}
Topics Covered: {df['extracted_topic'].nunique()}
Clusters Found: {optimal_k}

Most Common Topic: 
{df['extracted_topic'].mode()[0]}

Most Common Phase:
{df['phase'].mode()[0]}

Data Quality:
Complete Articles: {len(df)}
With Dates: {(df['date'] != '').sum()}
"""
ax9.text(0.1, 0.5, summary_text, fontsize=10, fontfamily='monospace',
        verticalalignment='center', transform=ax9.transAxes)
ax9.set_title('Summary Statistics')

plt.tight_layout()
plt.savefig('output/kumbh_ai_visualizations.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✅ Visualizations saved to output/kumbh_ai_visualizations.png")

# 7. Generate AI Insights Report
print("\n📝 Step 7: Generating AI insights report...")

report = []
report.append("="*70)
report.append("KUMBH MELA AI ANALYSIS REPORT")
report.append("="*70)
report.append(f"\nGenerated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
report.append(f"Dataset Size: {len(df)} articles")

report.append("\n" + "-"*70)
report.append("1. CLUSTERING RESULTS (AI Model)")
report.append("-"*70)

for cluster in cluster_analysis:
    report.append(f"\nCluster {cluster['cluster']} ({cluster['size']} articles, {cluster['size']/len(df)*100:.1f}%):")
    report.append(f"  • Dominant Topic: {cluster['dominant_topic']}")
    report.append(f"  • Key Keywords: {', '.join(cluster['top_keywords'])}")

report.append("\n" + "-"*70)
report.append("2. TEMPORAL PATTERNS")
report.append("-"*70)

for phase in ['before', 'during', 'after']:
    phase_articles = df[df['phase'] == phase]
    if len(phase_articles) > 0:
        report.append(f"\n{phase.upper()} Phase ({len(phase_articles)} articles):")
        top_phase_topics = phase_articles['extracted_topic'].value_counts().head(5)
        for topic, count in top_phase_topics.items():
            report.append(f"  • {topic}: {count} articles")

report.append("\n" + "-"*70)
report.append("3. YEAR-OVER-YEAR COMPARISON")
report.append("-"*70)

for year in ['2015', '2025']:
    year_articles = df[df['kumbh_year'] == year]
    if len(year_articles) > 0:
        report.append(f"\n{year} Kumbh Mela ({len(year_articles)} articles):")
        top_year_topics = year_articles['extracted_topic'].value_counts().head(5)
        for topic, count in top_year_topics.items():
            report.append(f"  • {topic}: {count} articles")

report.append("\n" + "-"*70)
report.append("4. KEY INSIGHTS")
report.append("-"*70)

most_discussed = df['extracted_topic'].mode()[0]
peak_phase = df['phase'].mode()[0]

report.append(f"\n• Most discussed topic: {most_discussed.upper()}")
report.append(f"• Peak coverage occurs during the {peak_phase} phase")
report.append(f"• {df['source_name'].nunique()} different news sources covered Kumbh Mela")
report.append(f"• {len(df[df['phase'] == 'during'])} articles focus on real-time coverage")

# Save report
with open('output/ai_insights_report.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(report))

print("   ✅ AI Insights Report saved to output/ai_insights_report.txt")

# Print summary to console
print("\n" + "="*60)
print("🎉 AI ANALYSIS COMPLETE!")
print("="*60)
print("\n📁 Output files generated:")
print("   • output/elbow_curve.png")
print("   • output/cluster_visualization.png")
print("   • output/kumbh_ai_visualizations.png")
print("   • output/ai_insights_report.txt")
print("\n📊 CLUSTER SUMMARY:")
for cluster in cluster_analysis:
    print(f"   Cluster {cluster['cluster']}: {cluster['dominant_topic']} ({cluster['size']} articles)")

print("\n✅ You can now view all outputs in the 'output' folder!")
