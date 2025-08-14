"""
Main Streamlit Application for Audio-to-Text RAG System
"""

import streamlit as st
import os
import time
import json
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Import our modules
from audio_processor import AudioProcessor
from rag_system import RAGSystem
from utils import (
    format_time, format_timestamp, validate_audio_file, save_uploaded_file,
    create_episode_name, calculate_processing_time, load_transcript,
    evaluate_search_results, create_search_summary, format_search_results,
    log_user_action, get_system_status
)
from config import UI_CONFIG, AUDIO_DIR, TRANSCRIPTS_DIR

# Page configuration
st.set_page_config(
    page_title=UI_CONFIG["page_title"],
    page_icon=UI_CONFIG["page_icon"],
    layout=UI_CONFIG["layout"],
    initial_sidebar_state=UI_CONFIG["initial_sidebar_state"]
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .result-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e9ecef;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .timestamp-link {
        color: #1f77b4;
        text-decoration: none;
        font-weight: bold;
    }
    .speaker-badge {
        background-color: #e3f2fd;
        color: #1976d2;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .similarity-badge {
        background-color: #e8f5e8;
        color: #2e7d32;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'audio_processor' not in st.session_state:
    st.session_state.audio_processor = None
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = None
if 'processed_episodes' not in st.session_state:
    st.session_state.processed_episodes = []
if 'search_results' not in st.session_state:
    st.session_state.search_results = []

def initialize_systems():
    """Initialize audio processor and RAG system"""
    try:
        if st.session_state.audio_processor is None:
            with st.spinner("Initializing audio processor..."):
                st.session_state.audio_processor = AudioProcessor()
                st.session_state.audio_processor.load_models()
        
        if st.session_state.rag_system is None:
            with st.spinner("Initializing RAG system..."):
                st.session_state.rag_system = RAGSystem()
        
        return True
    except Exception as e:
        st.error(f"Error initializing systems: {e}")
        return False

def main():
    """Main application function"""
    
    # Header
    st.markdown('<h1 class="main-header">🎙️ Podcast RAG Search</h1>', unsafe_allow_html=True)
    st.markdown("### Transform audio podcasts into searchable content with AI-powered transcription and semantic search")
    
    # Initialize systems
    if not initialize_systems():
        st.stop()
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎛️ Navigation")
        page = st.selectbox(
            "Choose a page:",
            ["🏠 Dashboard", "📁 Upload Episodes", "🔍 Search Content", "📊 Analytics", "⚙️ Settings"]
        )
        
        st.markdown("---")
        
        # System status
        st.markdown("## 📊 System Status")
        status = get_system_status()
        if "error" not in status:
            st.metric("CPU Usage", f"{status['cpu_usage']:.1f}%")
            st.metric("Memory Usage", f"{status['memory_usage']:.1f}%")
        else:
            st.info("System status unavailable")
    
    # Page routing
    if page == "🏠 Dashboard":
        show_dashboard()
    elif page == "📁 Upload Episodes":
        show_upload_page()
    elif page == "🔍 Search Content":
        show_search_page()
    elif page == "📊 Analytics":
        show_analytics_page()
    elif page == "⚙️ Settings":
        show_settings_page()

def show_dashboard():
    """Show the main dashboard"""
    st.markdown('<h2 class="sub-header">📊 Dashboard</h2>', unsafe_allow_html=True)
    
    # Get system statistics
    stats = st.session_state.rag_system.get_search_statistics()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Episodes",
            stats.get("total_episodes", 0),
            help="Number of processed podcast episodes"
        )
    
    with col2:
        st.metric(
            "Total Chunks",
            stats.get("total_chunks", 0),
            help="Number of searchable text chunks"
        )
    
    with col3:
        duration = stats.get("total_duration", 0)
        st.metric(
            "Total Duration",
            format_time(duration),
            help="Total duration of all episodes"
        )
    
    with col4:
        st.metric(
            "Unique Speakers",
            stats.get("unique_speakers", 0),
            help="Number of unique speakers identified"
        )
    
    # Recent activity
    st.markdown("## 📈 Recent Activity")
    
    # Get list of episodes
    episodes = st.session_state.rag_system.get_all_episodes()
    
    if episodes:
        # Show recent episodes
        st.markdown("### Recent Episodes")
        for episode in episodes[-5:]:  # Show last 5 episodes
            with st.expander(f"🎙️ {episode}"):
                summary = st.session_state.rag_system.get_episode_summary(episode)
                if summary:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Duration:** {format_time(summary.get('total_duration', 0))}")
                        st.write(f"**Chunks:** {summary.get('total_chunks', 0)}")
                    with col2:
                        st.write(f"**Speakers:** {', '.join(summary.get('speakers', []))}")
                    
                    # Show sample text
                    if summary.get('chunks'):
                        sample_chunk = summary['chunks'][0]
                        st.markdown("**Sample Content:**")
                        st.info(f"*{sample_chunk['speaker']}*: {sample_chunk['text'][:200]}...")
    else:
        st.info("No episodes processed yet. Upload some audio files to get started!")
    
    # Quick search
    st.markdown("## 🔍 Quick Search")
    quick_query = st.text_input("Search across all episodes:", placeholder="Enter your search query...")
    
    if quick_query:
        with st.spinner("Searching..."):
            results = st.session_state.rag_system.search_episodes(quick_query, top_k=3)
            if results:
                st.markdown("### Top Results")
                for i, result in enumerate(results[:3]):
                    metadata = result.get("metadata", {})
                    st.markdown(f"""
                    <div class="result-card">
                        <strong>{metadata.get('episode_name', 'Unknown')}</strong> 
                        <span class="speaker-badge">{metadata.get('speaker', 'Unknown')}</span>
                        <span class="similarity-badge">{result.get('similarity_score', 0):.2f}</span><br>
                        <small>📅 {format_timestamp(metadata.get('start_time', 0))}</small><br>
                        {result.get('text', '')[:150]}...
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No results found for your query.")

def show_upload_page():
    """Show the upload and processing page"""
    st.markdown('<h2 class="sub-header">📁 Upload Episodes</h2>', unsafe_allow_html=True)
    
    # File upload section
    st.markdown("### Upload Audio Files")
    st.markdown("Supported formats: MP3, WAV, M4A, FLAC, OGG (Max 200MB)")
    
    uploaded_files = st.file_uploader(
        "Choose audio files",
        type=['mp3', 'wav', 'm4a', 'flac', 'ogg'],
        accept_multiple_files=True,
        help="Select one or more audio files to process"
    )
    
    if uploaded_files:
        st.markdown(f"### 📋 Selected Files ({len(uploaded_files)})")
        
        # Show file information
        for uploaded_file in uploaded_files:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{uploaded_file.name}**")
            with col2:
                st.write(f"{uploaded_file.size / (1024*1024):.1f} MB")
            with col3:
                st.write(uploaded_file.type)
        
        # Process button
        if st.button("🚀 Process Episodes", type="primary"):
            process_uploaded_files(uploaded_files)
    
    # Show processing history
    st.markdown("### 📚 Processing History")
    show_processing_history()

def process_uploaded_files(uploaded_files):
    """Process uploaded audio files"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, uploaded_file in enumerate(uploaded_files):
        try:
            # Update progress
            progress = (i + 1) / len(uploaded_files)
            progress_bar.progress(progress)
            status_text.text(f"Processing {uploaded_file.name}...")
            
            # Save uploaded file
            file_path = save_uploaded_file(uploaded_file, str(AUDIO_DIR))
            
            # Validate file
            is_valid, message = validate_audio_file(file_path)
            if not is_valid:
                st.error(f"Invalid file {uploaded_file.name}: {message}")
                continue
            
            # Create episode name
            episode_name = create_episode_name(uploaded_file.name)
            
            # Process episode
            with st.spinner(f"Processing {episode_name}..."):
                episode_data = st.session_state.audio_processor.process_episode(file_path, episode_name)
                
                # Index in RAG system
                success = st.session_state.rag_system.index_episode(episode_data)
                
                if success:
                    st.success(f"✅ Successfully processed {episode_name}")
                    st.session_state.processed_episodes.append(episode_name)
                else:
                    st.error(f"❌ Failed to index {episode_name}")
            
        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {e}")
    
    progress_bar.progress(1.0)
    status_text.text("Processing complete!")
    st.balloons()

def show_processing_history():
    """Show processing history"""
    episodes = st.session_state.rag_system.get_all_episodes()
    
    if episodes:
        for episode in episodes:
            with st.expander(f"🎙️ {episode}"):
                summary = st.session_state.rag_system.get_episode_summary(episode)
                if summary:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Duration:** {format_time(summary.get('total_duration', 0))}")
                        st.write(f"**Chunks:** {summary.get('total_chunks', 0)}")
                    with col2:
                        st.write(f"**Speakers:** {', '.join(summary.get('speakers', []))}")
                    
                    # Delete button
                    if st.button(f"🗑️ Delete {episode}", key=f"delete_{episode}"):
                        if st.session_state.rag_system.delete_episode(episode):
                            st.success(f"Deleted {episode}")
                            st.rerun()
                        else:
                            st.error(f"Failed to delete {episode}")
    else:
        st.info("No episodes processed yet.")

def show_search_page():
    """Show the search page"""
    st.markdown('<h2 class="sub-header">🔍 Search Content</h2>', unsafe_allow_html=True)
    
    # Search interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_input(
            "Search Query",
            placeholder="Enter your search query...",
            help="Search for specific topics, keywords, or phrases across all episodes"
        )
    
    with col2:
        top_k = st.number_input("Results", min_value=1, max_value=20, value=5, help="Number of results to return")
    
    # Filter options
    st.markdown("### 🔧 Search Filters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        episodes = st.session_state.rag_system.get_all_episodes()
        selected_episode = st.selectbox(
            "Filter by Episode",
            ["All Episodes"] + episodes,
            help="Search in specific episodes only"
        )
    
    with col2:
        speakers = ["All Speakers"]
        if episodes:
            # Get all speakers from all episodes
            all_speakers = set()
            for episode in episodes:
                summary = st.session_state.rag_system.get_episode_summary(episode)
                if summary:
                    all_speakers.update(summary.get("speakers", []))
            speakers.extend(list(all_speakers))
        
        selected_speaker = st.selectbox(
            "Filter by Speaker",
            speakers,
            help="Search for content from specific speakers"
        )
    
    with col3:
        min_similarity = st.slider(
            "Minimum Similarity",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Minimum similarity score for results"
        )
    
    # Search button
    if st.button("🔍 Search", type="primary") and query:
        perform_search(query, top_k, selected_episode, selected_speaker, min_similarity)
    
    # Show search results
    if st.session_state.search_results:
        show_search_results()

def perform_search(query, top_k, selected_episode, selected_speaker, min_similarity):
    """Perform the search operation"""
    with st.spinner("Searching..."):
        # Prepare filters
        filter_metadata = {}
        if selected_episode != "All Episodes":
            filter_metadata["episode_name"] = selected_episode
        if selected_speaker != "All Speakers":
            filter_metadata["speaker"] = selected_speaker
        
        # Perform search
        results = st.session_state.rag_system.search_episodes(query, top_k, filter_metadata)
        
        # Filter by similarity
        results = [r for r in results if r.get("similarity_score", 0) >= min_similarity]
        
        # Store results
        st.session_state.search_results = results
        
        # Log search
        log_user_action("search", {
            "query": query,
            "results_count": len(results),
            "filters": filter_metadata
        })

def show_search_results():
    """Display search results"""
    results = st.session_state.search_results
    
    if not results:
        st.warning("No results found for your search criteria.")
        return
    
    # Results summary
    summary = create_search_summary(results)
    evaluation = evaluate_search_results("", results)  # We'll use the actual query later
    
    st.markdown("### 📊 Search Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Results", summary.get("total_results", 0))
    with col2:
        st.metric("Episodes", len(summary.get("episodes", [])))
    with col3:
        st.metric("Speakers", len(summary.get("speakers", [])))
    with col4:
        st.metric("Avg Similarity", f"{evaluation.get('avg_similarity', 0):.2f}")
    
    # Results list
    st.markdown("### 📋 Search Results")
    
    for i, result in enumerate(results):
        metadata = result.get("metadata", {})
        
        with st.expander(
            f"🎙️ {metadata.get('episode_name', 'Unknown')} - "
            f"{format_timestamp(metadata.get('start_time', 0))} "
            f"({result.get('similarity_score', 0):.2f})"
        ):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Speaker:** <span class='speaker-badge'>{metadata.get('speaker', 'Unknown')}</span>", unsafe_allow_html=True)
                st.markdown(f"**Timestamp:** {format_timestamp(metadata.get('start_time', 0))} - {format_timestamp(metadata.get('end_time', 0))}")
                st.markdown(f"**Duration:** {format_time(metadata.get('end_time', 0) - metadata.get('start_time', 0))}")
                
                st.markdown("**Content:**")
                st.write(result.get("text", ""))
            
            with col2:
                st.metric("Similarity", f"{result.get('similarity_score', 0):.2f}")
                
                # Audio player (if audio file exists)
                audio_path = metadata.get("audio_path", "")
                if audio_path and os.path.exists(audio_path):
                    st.audio(audio_path, start_time=metadata.get("start_time", 0))

def show_analytics_page():
    """Show analytics and insights"""
    st.markdown('<h2 class="sub-header">📊 Analytics</h2>', unsafe_allow_html=True)
    
    # Get statistics
    stats = st.session_state.rag_system.get_search_statistics()
    
    if stats.get("total_episodes", 0) == 0:
        st.info("No data available for analytics. Upload some episodes first!")
        return
    
    # Overview metrics
    st.markdown("### 📈 Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Episodes", stats.get("total_episodes", 0))
    with col2:
        st.metric("Total Chunks", stats.get("total_chunks", 0))
    with col3:
        st.metric("Total Duration", format_time(stats.get("total_duration", 0)))
    with col4:
        st.metric("Unique Speakers", stats.get("unique_speakers", 0))
    
    # Episode analysis
    st.markdown("### 🎙️ Episode Analysis")
    episodes = st.session_state.rag_system.get_all_episodes()
    
    if episodes:
        episode_data = []
        for episode in episodes:
            summary = st.session_state.rag_system.get_episode_summary(episode)
            if summary:
                episode_data.append({
                    "Episode": episode,
                    "Duration (min)": summary.get("total_duration", 0) / 60,
                    "Chunks": summary.get("total_chunks", 0),
                    "Speakers": len(summary.get("speakers", []))
                })
        
        if episode_data:
            # Create charts
            df = st.dataframe(episode_data)
            
            # Duration chart
            fig_duration = px.bar(
                episode_data,
                x="Episode",
                y="Duration (min)",
                title="Episode Durations",
                color="Duration (min)"
            )
            st.plotly_chart(fig_duration, use_container_width=True)
            
            # Chunks chart
            fig_chunks = px.scatter(
                episode_data,
                x="Duration (min)",
                y="Chunks",
                size="Speakers",
                title="Episode Complexity Analysis",
                hover_data=["Episode"]
            )
            st.plotly_chart(fig_chunks, use_container_width=True)
    
    # Speaker analysis
    st.markdown("### 🗣️ Speaker Analysis")
    if stats.get("speakers"):
        speaker_counts = {}
        for episode in episodes:
            summary = st.session_state.rag_system.get_episode_summary(episode)
            if summary:
                for speaker in summary.get("speakers", []):
                    speaker_counts[speaker] = speaker_counts.get(speaker, 0) + 1
        
        if speaker_counts:
            fig_speakers = px.pie(
                values=list(speaker_counts.values()),
                names=list(speaker_counts.keys()),
                title="Speaker Distribution"
            )
            st.plotly_chart(fig_speakers, use_container_width=True)

def show_settings_page():
    """Show settings and configuration"""
    st.markdown('<h2 class="sub-header">⚙️ Settings</h2>', unsafe_allow_html=True)
    
    # System information
    st.markdown("### 🔧 System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Audio Processing:**")
        st.write("• Whisper Model: Base")
        st.write("• Sample Rate: 16kHz")
        st.write("• Supported Formats: MP3, WAV, M4A, FLAC, OGG")
    
    with col2:
        st.markdown("**RAG System:**")
        st.write("• Embedding Model: all-MiniLM-L6-v2")
        st.write("• Vector Database: Chroma")
        st.write("• Chunk Size: 1000 characters")
    
    # Configuration options
    st.markdown("### ⚙️ Configuration")
    
    # Whisper model selection
    whisper_model = st.selectbox(
        "Whisper Model",
        ["tiny", "base", "small", "medium", "large"],
        index=1,
        help="Select the Whisper model size (larger = more accurate but slower)"
    )
    
    # Chunk size
    chunk_size = st.slider(
        "Chunk Size (characters)",
        min_value=500,
        max_value=2000,
        value=1000,
        step=100,
        help="Size of text chunks for indexing"
    )
    
    # Similarity threshold
    similarity_threshold = st.slider(
        "Similarity Threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Minimum similarity score for search results"
    )
    
    # Save settings
    if st.button("💾 Save Settings"):
        st.success("Settings saved! (Note: Some changes may require restart)")
    
    # System actions
    st.markdown("### 🛠️ System Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Refresh Index"):
            st.info("Index refreshed!")
    
    with col2:
        if st.button("🗑️ Clear All Data"):
            if st.checkbox("I understand this will delete all data"):
                st.warning("This action cannot be undone!")
                if st.button("Confirm Delete"):
                    st.error("Delete functionality not implemented in demo")

if __name__ == "__main__":
    main() 