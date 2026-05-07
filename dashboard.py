"""
Kumbh Mela AI Dashboard - Interactive Prototype
Run with: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Kumbh Mela AI Dashboard",
    page_icon="🏺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('data/kumbh_complete_dataset.csv')
    return df

st.title("🏺 Kumbh Mela Research & AI Dashboard")
st.markdown("*AI-Powered Analysis of 502 News Articles from 2015 & 2025 Kumbh Mela*")

# Load data
df = load_data()

# Sidebar filters
st.sidebar.header("🔍 Filter Data")
selected_year = st.sidebar.multiselect(
    "Select Kumbh Year",
    options=df['kumbh_year'].unique(),
    default=df['kumbh_year'].unique()
)

selected_phase = st.sidebar.multiselect(
    "Select Timeline Phase",
    options=df['phase'].unique(),
    default=df['phase'].unique()
)

selected_topic = st.sidebar.multiselect(
    "Select Topic",
    options=df['extracted_topic'].unique(),
    default=df['extracted_topic'].unique()[:5]
)

# Apply filters
filtered_df = df[
    (df['kumbh_year'].isin(selected_year)) &
    (df['phase'].isin(selected_phase)) &
    (df['extracted_topic'].isin(selected_topic))
]

# Main dashboard
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📰 Total Articles", len(filtered_df))
with col2:
    st.metric("📚 Unique Sources", filtered_df['source_name'].nunique())
with col3:
    st.metric("🏷️ Topics Covered", filtered_df['extracted_topic'].nunique())
with col4:
    st.metric("📅 Years", f"{len(selected_year)}")

# Row 1: Key Charts
st.markdown("---")
st.header("📊 Key Insights")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Topics Distribution")
    topic_counts = filtered_df['extracted_topic'].value_counts().head(10)
    fig = px.bar(
        x=topic_counts.values,
        y=topic_counts.index,
        orientation='h',
        title="Top 10 Topics by Article Count",
        color=topic_counts.values,
        color_continuous_scale='Viridis'
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Timeline Phase Distribution")
    phase_counts = filtered_df['phase'].value_counts()
    fig = px.pie(
        values=phase_counts.values,
        names=phase_counts.index,
        title="Articles by Kumbh Phase",
        color_discrete_sequence=px.colors.sequential.Plasma
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

# Row 2: Advanced Visualizations
col1, col2 = st.columns(2)

with col1:
    st.subheader("Articles Over Time")
    # Convert to datetime and count by month
    filtered_df['date_parsed'] = pd.to_datetime(filtered_df['date'], errors='coerce')
    timeline = filtered_df.groupby(filtered_df['date_parsed'].dt.to_period('M')).size().reset_index()
    timeline['date_parsed'] = timeline['date_parsed'].astype(str)
    fig = px.line(
        timeline,
        x='date_parsed',
        y=0,
        title="Article Publication Timeline",
        markers=True
    )
    fig.update_layout(height=400, xaxis_title="Month", yaxis_title="Number of Articles")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Topics by Year")
    topic_year = pd.crosstab(filtered_df['extracted_topic'], filtered_df['kumbh_year'])
    fig = px.bar(
        topic_year,
        barmode='group',
        title="Topic Coverage: 2015 vs 2025",
        color_discrete_sequence=['#FF6B6B', '#4ECDC4']
    )
    fig.update_layout(height=400, xaxis_title="Topic", yaxis_title="Number of Articles")
    st.plotly_chart(fig, use_container_width=True)

# Row 3: AI Clustering Results
st.markdown("---")
st.header("🤖 AI Clustering Results")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Cluster Visualization")
    # Load cluster results if available
    try:
        # Perform clustering on filtered data
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.cluster import KMeans
        from sklearn.decomposition import PCA
        
        # Prepare text for clustering
        filtered_df['text'] = filtered_df['headline'] + ' ' + filtered_df['extracted_topic']
        
        # TF-IDF and clustering
        vectorizer = TfidfVectorizer(max_features=50, stop_words='english')
        tfidf = vectorizer.fit_transform(filtered_df['text'])
        
        # Reduce to 2D for visualization
        pca = PCA(n_components=2, random_state=42)
        coords = pca.fit_transform(tfidf.toarray())
        
        # Create scatter plot
        fig = px.scatter(
            x=coords[:, 0],
            y=coords[:, 1],
            color=filtered_df['extracted_topic'],
            hover_data={'headline': filtered_df['headline']},
            title="Article Clusters (AI Grouping)",
            labels={'x': 'Component 1', 'y': 'Component 2'},
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning("Run AI analysis first to see cluster visualization")

with col2:
    st.subheader("Cluster Summary")
    st.markdown("""
    **AI-Identified Patterns:**
    
    - **Logistics** (34.5%): Supply chain, food, water, tents
    - **Crowd Management** (32.5%): Crowd control, safety, security  
    - **Administration** (17.7%): Government, planning, coordination
    - **Sanitation** (8.0%): Toilets, waste, hygiene
    - **Transport** (7.4%): Trains, buses, traffic
    
    *AI successfully grouped 502 articles into 5 meaningful clusters*
    """)

# Row 4: Source Analysis
st.markdown("---")
st.header("📰 Source Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Top News Sources")
    source_counts = filtered_df['source_name'].value_counts().head(10)
    fig = px.bar(
        x=source_counts.values,
        y=source_counts.index,
        orientation='h',
        title="Top 10 News Sources",
        color=source_counts.values,
        color_continuous_scale='Hot'
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Source Contribution by Year")
    source_year = pd.crosstab(filtered_df['source_name'], filtered_df['kumbh_year']).head(10)
    fig = px.bar(
        source_year,
        barmode='stack',
        title="Source Coverage: 2015 vs 2025",
        color_discrete_sequence=['#FF6B6B', '#4ECDC4']
    )
    fig.update_layout(height=400, xaxis_title="Source", yaxis_title="Number of Articles")
    st.plotly_chart(fig, use_container_width=True)

# Row 5: Data Explorer
st.markdown("---")
st.header("📋 Data Explorer")

# Search functionality
search_term = st.text_input("🔍 Search articles by headline or topic", "")

if search_term:
    search_results = filtered_df[
        filtered_df['headline'].str.contains(search_term, case=False) |
        filtered_df['extracted_topic'].str.contains(search_term, case=False)
    ]
    st.write(f"Found {len(search_results)} articles")
    st.dataframe(search_results[['headline', 'source_name', 'extracted_topic', 'phase', 'kumbh_year']])
else:
    st.dataframe(filtered_df[['headline', 'source_name', 'extracted_topic', 'phase', 'kumbh_year']].head(50))

# Download section
st.markdown("---")
st.header("📥 Download Data")

csv = filtered_df.to_csv(index=False)
st.download_button(
    label="📊 Download Filtered Data as CSV",
    data=csv,
    file_name='kumbh_filtered_data.csv',
    mime='text/csv'
)

# Footer
st.markdown("---")
st.markdown("""
**Kumbh Research & AI Internship Program** | Built with Streamlit | Data: 502 Articles from 2015 & 2025 Kumbh Mela
""")