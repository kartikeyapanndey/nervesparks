#!/usr/bin/env python3
"""
Quick Start Script for Audio-to-Text RAG System
This script helps you get the system up and running quickly.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg is installed")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ FFmpeg not found")
    print("Please install FFmpeg:")
    print("  Ubuntu/Debian: sudo apt install ffmpeg")
    print("  macOS: brew install ffmpeg")
    print("  Windows: Download from https://ffmpeg.org/download.html")
    return False

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def check_api_keys():
    """Check if API keys are set"""
    openai_key = os.getenv('OPENAI_API_KEY')
    huggingface_token = os.getenv('HUGGINGFACE_TOKEN')
    
    if not openai_key:
        print("⚠️  Warning: OPENAI_API_KEY not set")
        print("   Some features may not work properly")
        print("   Set it with: export OPENAI_API_KEY='your-key-here'")
    else:
        print("✅ OPENAI_API_KEY is set")
    
    if not huggingface_token:
        print("⚠️  Warning: HUGGINGFACE_TOKEN not set")
        print("   Speaker diarization may not work")
        print("   Set it with: export HUGGINGFACE_TOKEN='your-token-here'")
    else:
        print("✅ HUGGINGFACE_TOKEN is set")
    
    return openai_key is not None or huggingface_token is not None

def create_sample_data():
    """Create sample data directories"""
    directories = [
        'data/audio',
        'data/transcripts', 
        'data/embeddings',
        'models/saved_models'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Sample data directories created")

def run_tests():
    """Run basic tests"""
    print("🧪 Running basic tests...")
    try:
        result = subprocess.run([sys.executable, '-m', 'pytest', 'tests/test_basic.py', '-v'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Tests passed")
            return True
        else:
            print("⚠️  Some tests failed")
            print(result.stdout)
            return False
    except Exception as e:
        print(f"⚠️  Could not run tests: {e}")
        return False

def start_application():
    """Start the Streamlit application"""
    print("\n🚀 Starting Podcast RAG Search...")
    print("📱 The application will open in your browser at http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'app/main.py',
            '--server.port', '8501',
            '--server.address', 'localhost',
            '--browser.gatherUsageStats', 'false'
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

def main():
    """Main quick start function"""
    print("🎙️ Audio-to-Text RAG System - Quick Start")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_ffmpeg():
        print("\nPlease install FFmpeg and run this script again.")
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("\nPlease fix the installation issues and run this script again.")
        sys.exit(1)
    
    # Check API keys
    check_api_keys()
    
    # Create directories
    create_sample_data()
    
    # Run tests
    run_tests()
    
    # Start application
    start_application()

if __name__ == "__main__":
    main() 