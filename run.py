#!/usr/bin/env python3
"""
Simple run script for the Audio-to-Text RAG System
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run the Streamlit application"""
    
    # Check if we're in the right directory
    if not Path("app/main.py").exists():
        print("Error: app/main.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Check if requirements are installed
    try:
        import streamlit
        import openai
        import whisper
        import chromadb
        import sentence_transformers
    except ImportError as e:
        print(f"Error: Missing required package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        sys.exit(1)
    
    # Set environment variables if not already set
    if not os.getenv("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY not set. Some features may not work.")
        print("You can set it with: export OPENAI_API_KEY='your-key-here'")
    
    # Run Streamlit
    print("🚀 Starting Podcast RAG Search...")
    print("📱 The application will open in your browser at http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app/main.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 