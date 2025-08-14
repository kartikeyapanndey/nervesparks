"""
Configuration settings for Audio-to-Text RAG System
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
AUDIO_DIR = DATA_DIR / "audio"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
MODELS_DIR = BASE_DIR / "models" / "saved_models"

# Create directories if they don't exist
for dir_path in [DATA_DIR, AUDIO_DIR, TRANSCRIPTS_DIR, EMBEDDINGS_DIR, MODELS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Audio Processing Configuration
AUDIO_CONFIG = {
    "supported_formats": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
    "sample_rate": 16000,
    "chunk_duration": 30,  # seconds per chunk
    "overlap_duration": 5,  # seconds overlap between chunks
    "noise_reduction": True,
    "normalize_audio": True,
}

# Whisper Configuration
WHISPER_CONFIG = {
    "model_name": "base",  # Options: tiny, base, small, medium, large
    "language": None,  # None for auto-detection
    "task": "transcribe",
    "temperature": 0.0,
    "best_of": 5,
    "beam_size": 5,
    "patience": 2.0,
    "length_penalty": 1.0,
    "suppress_tokens": [-1],
    "initial_prompt": None,
    "condition_on_previous_text": True,
    "temperature_increment_on_fallback": 0.2,
    "compression_ratio_threshold": 2.4,
    "logprob_threshold": -1.0,
    "no_speech_threshold": 0.6,
}

# Speaker Diarization Configuration
DIARIZATION_CONFIG = {
    "min_speakers": 1,
    "max_speakers": 10,
    "min_speaker_duration": 1.0,  # seconds
    "clustering_threshold": 0.7,
}

# RAG Configuration
RAG_CONFIG = {
    "chunk_size": 1000,  # characters per chunk
    "chunk_overlap": 200,  # characters overlap
    "embedding_model": "all-MiniLM-L6-v2",  # Sentence Transformers model
    "top_k": 5,  # number of chunks to retrieve
    "similarity_threshold": 0.7,
    "max_context_length": 4000,  # tokens for context window
}

# Vector Database Configuration
VECTOR_DB_CONFIG = {
    "collection_name": "podcast_episodes",
    "distance_metric": "cosine",
    "embedding_function": "sentence-transformers",
    "persist_directory": str(EMBEDDINGS_DIR),
}

# UI Configuration
UI_CONFIG = {
    "page_title": "Podcast RAG Search",
    "page_icon": "🎙️",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "max_upload_size": 200,  # MB
    "supported_audio_formats": "mp3,wav,m4a,flac,ogg",
}

# Model Configuration
MODEL_CONFIG = {
    "cache_dir": str(MODELS_DIR),
    "device": "auto",  # auto, cpu, cuda
    "use_gpu": True,
    "batch_size": 1,
}

# Evaluation Configuration
EVALUATION_CONFIG = {
    "metrics": ["precision", "recall", "f1_score", "latency"],
    "test_queries": [
        "What is the main topic discussed?",
        "Who are the speakers?",
        "What are the key insights?",
        "What time does the discussion start?",
    ],
    "evaluation_dataset": "test_queries.json",
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "podcast_rag.log",
}

# API Configuration
API_CONFIG = {
    "openai_api_key": os.getenv("OPENAI_API_KEY"),
    "huggingface_token": os.getenv("HUGGINGFACE_TOKEN"),
    "timeout": 30,
    "retry_attempts": 3,
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    "max_concurrent_uploads": 3,
    "max_processing_time": 300,  # seconds
    "enable_caching": True,
    "cache_ttl": 3600,  # seconds
}

# Security Configuration
SECURITY_CONFIG = {
    "allowed_file_types": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
    "max_file_size": 200 * 1024 * 1024,  # 200MB
    "sanitize_filenames": True,
    "validate_audio_files": True,
} 