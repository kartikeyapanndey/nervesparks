# API Documentation - Audio-to-Text RAG System

## Overview

This document provides comprehensive API documentation for the Audio-to-Text RAG (Retrieval-Augmented Generation) system designed for podcast search and analysis.

## System Architecture

The system consists of three main components:

1. **Audio Processor** (`audio_processor.py`) - Handles audio transcription and speaker diarization
2. **RAG System** (`rag_system.py`) - Manages vector search and retrieval
3. **Web Interface** (`main.py`) - Streamlit-based user interface

## Audio Processor API

### Class: AudioProcessor

#### Methods

##### `__init__()`
Initializes the audio processor with Whisper and diarization models.

**Returns:** None

##### `load_models()`
Loads Whisper and speaker diarization models.

**Returns:** None

**Raises:** Exception if model loading fails

##### `preprocess_audio(audio_path: str) -> str`
Preprocesses audio file for better transcription quality.

**Parameters:**
- `audio_path` (str): Path to the audio file

**Returns:** Path to the processed audio file

**Raises:** Exception if preprocessing fails

##### `transcribe_audio(audio_path: str) -> Dict`
Transcribes audio using OpenAI Whisper.

**Parameters:**
- `audio_path` (str): Path to the audio file

**Returns:** Dictionary containing transcription results

**Example Response:**
```json
{
  "text": "Full transcription text...",
  "segments": [
    {
      "start": 0.0,
      "end": 10.0,
      "text": "Segment text..."
    }
  ],
  "language": "en",
  "duration": 3600.0
}
```

##### `perform_speaker_diarization(audio_path: str) -> Dict`
Performs speaker diarization using pyannote.audio.

**Parameters:**
- `audio_path` (str): Path to the audio file

**Returns:** Dictionary containing speaker segments

**Example Response:**
```json
{
  "speaker_segments": [
    {
      "speaker": "SPEAKER_00",
      "start": 0.0,
      "end": 30.0,
      "duration": 30.0
    }
  ]
}
```

##### `process_episode(audio_path: str, episode_name: str) -> Dict`
Complete processing pipeline for a podcast episode.

**Parameters:**
- `audio_path` (str): Path to the audio file
- `episode_name` (str): Name of the episode

**Returns:** Complete episode data

**Example Response:**
```json
{
  "episode_name": "Sample Episode",
  "audio_path": "/path/to/audio.mp3",
  "duration": 3600.0,
  "language": "en",
  "transcription": {...},
  "diarization": {...},
  "chunks": [...],
  "processed_at": "2024-01-01T00:00:00"
}
```

## RAG System API

### Class: RAGSystem

#### Methods

##### `__init__()`
Initializes the RAG system with embedding model and vector database.

**Returns:** None

##### `initialize_system()`
Initializes embedding model and Chroma vector database.

**Returns:** None

**Raises:** Exception if initialization fails

##### `chunk_text(text: str, metadata: Dict) -> List[Dict]`
Chunks text into smaller segments for better retrieval.

**Parameters:**
- `text` (str): Text to chunk
- `metadata` (Dict): Metadata for the chunks

**Returns:** List of text chunks with metadata

**Example Response:**
```json
[
  {
    "text": "Chunk text...",
    "start_char": 0,
    "end_char": 1000,
    "metadata": {...}
  }
]
```

##### `create_embeddings(texts: List[str]) -> List[List[float]]`
Creates embeddings for text chunks.

**Parameters:**
- `texts` (List[str]): List of text strings

**Returns:** List of embedding vectors

##### `index_episode(episode_data: Dict) -> bool`
Indexes a podcast episode in the vector database.

**Parameters:**
- `episode_data` (Dict): Episode data from audio processor

**Returns:** True if indexing successful, False otherwise

##### `search_episodes(query: str, top_k: int = None, filter_metadata: Dict = None) -> List[Dict]`
Searches for relevant content across podcast episodes.

**Parameters:**
- `query` (str): Search query
- `top_k` (int, optional): Number of results to return
- `filter_metadata` (Dict, optional): Metadata filters

**Returns:** List of search results

**Example Response:**
```json
[
  {
    "id": "episode_0",
    "text": "Relevant text...",
    "metadata": {
      "episode_name": "Sample Episode",
      "speaker": "SPEAKER_00",
      "start_time": 0.0,
      "end_time": 30.0
    },
    "similarity_score": 0.85
  }
]
```

##### `get_episode_summary(episode_name: str) -> Dict`
Gets summary information for a specific episode.

**Parameters:**
- `episode_name` (str): Name of the episode

**Returns:** Episode summary

**Example Response:**
```json
{
  "episode_name": "Sample Episode",
  "total_chunks": 120,
  "total_duration": 3600.0,
  "speakers": ["SPEAKER_00", "SPEAKER_01"],
  "full_text": "Complete episode text...",
  "chunks": [...]
}
```

##### `get_all_episodes() -> List[str]`
Gets list of all indexed episodes.

**Returns:** List of episode names

##### `delete_episode(episode_name: str) -> bool`
Deletes an episode from the vector database.

**Parameters:**
- `episode_name` (str): Name of the episode to delete

**Returns:** True if deletion successful, False otherwise

##### `get_search_statistics() -> Dict`
Gets statistics about the indexed data.

**Returns:** System statistics

**Example Response:**
```json
{
  "total_chunks": 1500,
  "total_episodes": 25,
  "total_duration": 90000.0,
  "unique_speakers": 15,
  "speakers": ["SPEAKER_00", "SPEAKER_01", ...]
}
```

## Utility Functions API

### Time Formatting

##### `format_time(seconds: float) -> str`
Formats seconds to human-readable time string.

**Parameters:**
- `seconds` (float): Time in seconds

**Returns:** Formatted time string

**Examples:**
- `format_time(30)` → `"30.0s"`
- `format_time(90)` → `"1m 30s"`
- `format_time(3665)` → `"1h 1m 5s"`

##### `format_timestamp(seconds: float) -> str`
Formats seconds to timestamp format (HH:MM:SS).

**Parameters:**
- `seconds` (float): Time in seconds

**Returns:** Timestamp string

**Examples:**
- `format_timestamp(65)` → `"01:05"`
- `format_timestamp(3665)` → `"01:01:05"`

### File Handling

##### `validate_audio_file(file_path: str) -> Tuple[bool, str]`
Validates uploaded audio file.

**Parameters:**
- `file_path` (str): Path to the audio file

**Returns:** Tuple of (is_valid, message)

##### `sanitize_filename(filename: str) -> str`
Sanitizes filename for safe storage.

**Parameters:**
- `filename` (str): Original filename

**Returns:** Sanitized filename

##### `create_episode_name(filename: str) -> str`
Creates a clean episode name from filename.

**Parameters:**
- `filename` (str): Original filename

**Returns:** Clean episode name

### Search Evaluation

##### `evaluate_search_results(query: str, results: List[Dict]) -> Dict`
Evaluates search results quality.

**Parameters:**
- `query` (str): Search query
- `results` (List[Dict]): Search results

**Returns:** Evaluation metrics

**Example Response:**
```json
{
  "total_results": 5,
  "avg_similarity": 0.82,
  "relevance_score": 0.75,
  "similarities": [0.85, 0.80, 0.79, 0.81, 0.85],
  "relevance_scores": [0.8, 0.7, 0.8, 0.7, 0.8]
}
```

##### `create_search_summary(results: List[Dict]) -> Dict`
Creates a summary of search results.

**Parameters:**
- `results` (List[Dict]): Search results

**Returns:** Search summary

**Example Response:**
```json
{
  "episodes": ["Episode 1", "Episode 2"],
  "speakers": ["Speaker A", "Speaker B"],
  "time_range": {
    "earliest": 0.0,
    "latest": 1800.0,
    "total_duration": 1800.0
  },
  "total_results": 5
}
```

## Configuration

### Audio Processing Configuration

```python
AUDIO_CONFIG = {
    "supported_formats": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
    "sample_rate": 16000,
    "chunk_duration": 30,
    "overlap_duration": 5,
    "noise_reduction": True,
    "normalize_audio": True,
}
```

### Whisper Configuration

```python
WHISPER_CONFIG = {
    "model_name": "base",
    "language": None,
    "task": "transcribe",
    "temperature": 0.0,
    "best_of": 5,
    "beam_size": 5,
}
```

### RAG Configuration

```python
RAG_CONFIG = {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "embedding_model": "all-MiniLM-L6-v2",
    "top_k": 5,
    "similarity_threshold": 0.7,
    "max_context_length": 4000,
}
```

## Error Handling

The system uses comprehensive error handling with logging. All methods may raise exceptions for:

- File not found errors
- Invalid audio formats
- Model loading failures
- Database connection issues
- Memory allocation errors

## Performance Considerations

- **Audio Processing**: Processing time scales linearly with audio duration
- **Embedding Generation**: Batch processing for multiple texts
- **Vector Search**: Optimized with Chroma's indexing
- **Memory Usage**: Models are loaded once and reused

## Security

- File validation for uploaded audio
- Filename sanitization
- Size limits on uploads
- Secure model loading

## Dependencies

Key dependencies include:
- `whisper` - Audio transcription
- `pyannote.audio` - Speaker diarization
- `sentence-transformers` - Text embeddings
- `chromadb` - Vector database
- `streamlit` - Web interface
- `librosa` - Audio processing
- `torch` - Deep learning framework 