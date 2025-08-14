# Audio-to-Text RAG for Podcast Search

A multimodal RAG (Retrieval-Augmented Generation) system that processes audio podcasts, converts them to searchable text, and allows users to query specific topics mentioned across multiple episodes with timestamp references.

## 🎯 Problem Statement

This system addresses the challenge of searching through audio podcast content by:
- Converting audio to searchable text with high accuracy
- Indexing content across multiple podcast episodes
- Enabling topic-based querying with contextual understanding
- Providing timestamp references for audio segments
- Supporting multi-episode search capabilities

## 🚀 Key Features

- **Audio-to-Text Conversion**: High-accuracy speech-to-text using Whisper
- **Speaker Diarization**: Identify and separate different speakers
- **Vector Search**: Semantic search across podcast episodes
- **Timestamp Mapping**: Direct links to audio segments
- **Multi-Episode Search**: Search across entire podcast libraries
- **Topic Clustering**: Group related content across episodes
- **Interactive UI**: Streamlit-based web interface

## 🛠️ Technical Architecture

### Core Components

1. **Audio Processing Pipeline**
   - Audio preprocessing and noise reduction
   - Speech-to-text conversion using OpenAI Whisper
   - Speaker identification and diarization
   - Temporal indexing and timestamp mapping

2. **RAG System**
   - Text chunking and embedding generation
   - Vector database storage (Chroma)
   - Semantic search and retrieval
   - Context-aware response generation

3. **Web Interface**
   - Streamlit-based user interface
   - Real-time search capabilities
   - Audio playback with timestamp navigation
   - Episode management and upload

## 📁 Project Structure

```
podcast-rag/
├── app/
│   ├── main.py                 # Streamlit application
│   ├── audio_processor.py      # Audio processing utilities
│   ├── rag_system.py          # RAG implementation
│   └── utils.py               # Helper functions
├── data/
│   ├── audio/                 # Audio files storage
│   ├── transcripts/           # Generated transcripts
│   └── embeddings/            # Vector embeddings
├── models/
│   └── saved_models/          # Saved model files
├── requirements.txt           # Python dependencies
├── config.py                 # Configuration settings
└── README.md                 # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- FFmpeg (for audio processing)
- OpenAI API key (for Whisper)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd podcast-rag
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

4. Run the application:
```bash
streamlit run app/main.py
```

## 📊 Usage

1. **Upload Audio Files**: Upload podcast episodes in MP3, WAV, or M4A format
2. **Process Episodes**: The system will automatically transcribe and index the content
3. **Search Content**: Query specific topics, keywords, or phrases
4. **Navigate Results**: Click on timestamps to jump to specific audio segments
5. **Explore Episodes**: Browse through different episodes and their content

## 🔧 Configuration

Edit `config.py` to customize:
- Audio processing parameters
- Chunking strategies
- Embedding models
- Vector database settings
- UI preferences

## 📈 Evaluation Metrics

The system includes evaluation metrics for:
- **Retrieval Accuracy**: Precision and recall of search results
- **Latency**: Response time for queries
- **Transcription Quality**: WER (Word Error Rate) assessment
- **User Experience**: Relevance scoring and feedback

## 🛠️ Technical Implementation

### Audio Processing
- **Whisper Model**: OpenAI's Whisper for high-accuracy transcription
- **Speaker Diarization**: Pyannote.audio for speaker identification
- **Noise Reduction**: Audio preprocessing for better quality

### RAG System
- **Embeddings**: Sentence Transformers for semantic understanding
- **Vector Database**: Chroma for efficient similarity search
- **Chunking**: Semantic chunking with overlap for context preservation
- **Retrieval**: Top-k retrieval with relevance scoring

### Web Interface
- **Streamlit**: Interactive web application
- **Real-time Processing**: Live audio upload and processing
- **Responsive Design**: Mobile-friendly interface

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔗 Links

- **Live Demo**: [Deployed Application Link]
- **GitHub Repository**: [Repository Link]
- **Documentation**: [Documentation Link]

## 🙏 Acknowledgments

- OpenAI for Whisper model
- HuggingFace for transformer models
- Streamlit for the web framework
- Chroma for vector database 