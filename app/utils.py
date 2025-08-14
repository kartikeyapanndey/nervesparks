"""
Utility functions for Podcast RAG System
"""

import os
import json
import time
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
from config import SECURITY_CONFIG, AUDIO_CONFIG

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def format_time(seconds: float) -> str:
    """Format seconds to human-readable time string"""
    try:
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            return f"{hours}h {minutes}m {secs}s"
    except Exception as e:
        logger.error(f"Error formatting time: {e}")
        return f"{seconds:.1f}s"

def format_timestamp(seconds: float) -> str:
    """Format seconds to timestamp format (HH:MM:SS)"""
    try:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    except Exception as e:
        logger.error(f"Error formatting timestamp: {e}")
        return "00:00"

def validate_audio_file(file_path: str) -> Tuple[bool, str]:
    """Validate uploaded audio file"""
    try:
        # Check file extension
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in SECURITY_CONFIG["allowed_file_types"]:
            return False, f"Unsupported file type: {file_ext}"
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > SECURITY_CONFIG["max_file_size"]:
            return False, f"File too large: {file_size / (1024*1024):.1f}MB"
        
        # Check if file exists and is readable
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        if not os.access(file_path, os.R_OK):
            return False, "File is not readable"
        
        return True, "File is valid"
        
    except Exception as e:
        logger.error(f"Error validating audio file: {e}")
        return False, f"Validation error: {str(e)}"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    try:
        # Remove or replace unsafe characters
        unsafe_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in unsafe_chars:
            filename = filename.replace(char, '_')
        
        # Remove leading/trailing spaces and dots
        filename = filename.strip('. ')
        
        # Limit length
        if len(filename) > 100:
            name, ext = os.path.splitext(filename)
            filename = name[:100-len(ext)] + ext
        
        return filename
        
    except Exception as e:
        logger.error(f"Error sanitizing filename: {e}")
        return "unnamed_file"

def create_episode_name(filename: str) -> str:
    """Create a clean episode name from filename"""
    try:
        # Remove extension
        name = Path(filename).stem
        
        # Replace underscores and dashes with spaces
        name = name.replace('_', ' ').replace('-', ' ')
        
        # Capitalize words
        name = ' '.join(word.capitalize() for word in name.split())
        
        return name
        
    except Exception as e:
        logger.error(f"Error creating episode name: {e}")
        return "Unknown Episode"

def calculate_processing_time(start_time: float) -> str:
    """Calculate and format processing time"""
    try:
        elapsed_time = time.time() - start_time
        return format_time(elapsed_time)
    except Exception as e:
        logger.error(f"Error calculating processing time: {e}")
        return "Unknown"

def save_uploaded_file(uploaded_file, directory: str) -> str:
    """Save uploaded file to directory"""
    try:
        # Create directory if it doesn't exist
        Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Sanitize filename
        filename = sanitize_filename(uploaded_file.name)
        file_path = Path(directory) / filename
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        logger.info(f"File saved: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Error saving uploaded file: {e}")
        raise

def load_transcript(transcript_path: str) -> Dict:
    """Load transcript from JSON file"""
    try:
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript = json.load(f)
        return transcript
    except Exception as e:
        logger.error(f"Error loading transcript: {e}")
        return {}

def save_transcript(transcript: Dict, transcript_path: str) -> bool:
    """Save transcript to JSON file"""
    try:
        with open(transcript_path, 'w', encoding='utf-8') as f:
            json.dump(transcript, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error saving transcript: {e}")
        return False

def get_file_info(file_path: str) -> Dict:
    """Get information about a file"""
    try:
        stat = os.stat(file_path)
        return {
            "filename": Path(file_path).name,
            "size": stat.st_size,
            "size_mb": stat.st_size / (1024 * 1024),
            "created": datetime.fromtimestamp(stat.st_ctime),
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "extension": Path(file_path).suffix.lower()
        }
    except Exception as e:
        logger.error(f"Error getting file info: {e}")
        return {}

def calculate_similarity_score(text1: str, text2: str) -> float:
    """Calculate similarity between two text strings"""
    try:
        # Simple Jaccard similarity
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
        
    except Exception as e:
        logger.error(f"Error calculating similarity: {e}")
        return 0.0

def evaluate_search_results(query: str, results: List[Dict]) -> Dict:
    """Evaluate search results quality"""
    try:
        if not results:
            return {
                "total_results": 0,
                "avg_similarity": 0.0,
                "relevance_score": 0.0
            }
        
        # Calculate average similarity
        similarities = [r.get("similarity_score", 0.0) for r in results]
        avg_similarity = np.mean(similarities)
        
        # Calculate relevance score based on query terms
        query_terms = set(query.lower().split())
        relevance_scores = []
        
        for result in results:
            result_text = result.get("text", "").lower()
            result_terms = set(result_text.split())
            
            if query_terms and result_terms:
                overlap = len(query_terms.intersection(result_terms))
                relevance = overlap / len(query_terms)
                relevance_scores.append(relevance)
            else:
                relevance_scores.append(0.0)
        
        avg_relevance = np.mean(relevance_scores)
        
        return {
            "total_results": len(results),
            "avg_similarity": avg_similarity,
            "relevance_score": avg_relevance,
            "similarities": similarities,
            "relevance_scores": relevance_scores
        }
        
    except Exception as e:
        logger.error(f"Error evaluating search results: {e}")
        return {}

def create_search_summary(results: List[Dict]) -> Dict:
    """Create a summary of search results"""
    try:
        if not results:
            return {"episodes": [], "speakers": [], "time_range": None}
        
        # Get unique episodes
        episodes = list(set([r.get("metadata", {}).get("episode_name", "") for r in results]))
        episodes = [ep for ep in episodes if ep]
        
        # Get unique speakers
        speakers = list(set([r.get("metadata", {}).get("speaker", "") for r in results]))
        speakers = [sp for sp in speakers if sp and sp != "Unknown"]
        
        # Get time range
        start_times = [r.get("metadata", {}).get("start_time", 0) for r in results]
        end_times = [r.get("metadata", {}).get("end_time", 0) for r in results]
        
        if start_times and end_times:
            time_range = {
                "earliest": min(start_times),
                "latest": max(end_times),
                "total_duration": sum(end_times) - sum(start_times)
            }
        else:
            time_range = None
        
        return {
            "episodes": episodes,
            "speakers": speakers,
            "time_range": time_range,
            "total_results": len(results)
        }
        
    except Exception as e:
        logger.error(f"Error creating search summary: {e}")
        return {}

def format_search_results(results: List[Dict]) -> List[Dict]:
    """Format search results for display"""
    try:
        formatted_results = []
        
        for result in results:
            metadata = result.get("metadata", {})
            
            formatted_result = {
                "id": result.get("id", ""),
                "text": result.get("text", ""),
                "episode": metadata.get("episode_name", "Unknown"),
                "speaker": metadata.get("speaker", "Unknown"),
                "start_time": metadata.get("start_time", 0),
                "end_time": metadata.get("end_time", 0),
                "timestamp": format_timestamp(metadata.get("start_time", 0)),
                "similarity": result.get("similarity_score", 0.0),
                "duration": metadata.get("end_time", 0) - metadata.get("start_time", 0)
            }
            
            formatted_results.append(formatted_result)
        
        return formatted_results
        
    except Exception as e:
        logger.error(f"Error formatting search results: {e}")
        return []

def create_audio_player_html(audio_path: str, start_time: float = 0) -> str:
    """Create HTML audio player with timestamp"""
    try:
        html = f"""
        <audio controls style="width: 100%;">
            <source src="{audio_path}" type="audio/mpeg">
            Your browser does not support the audio element.
        </audio>
        <script>
            document.querySelector('audio').currentTime = {start_time};
        </script>
        """
        return html
    except Exception as e:
        logger.error(f"Error creating audio player HTML: {e}")
        return ""

def log_user_action(action: str, details: Dict = None):
    """Log user actions for analytics"""
    try:
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "details": details or {}
        }
        
        # In a real application, you might want to save this to a database
        logger.info(f"User action: {action} - {details}")
        
    except Exception as e:
        logger.error(f"Error logging user action: {e}")

def get_system_status() -> Dict:
    """Get system status and health information"""
    try:
        import psutil
        
        status = {
            "cpu_usage": psutil.cpu_percent(),
            "memory_usage": psutil.virtual_memory().percent,
            "disk_usage": psutil.disk_usage('/').percent,
            "timestamp": datetime.now().isoformat()
        }
        
        return status
        
    except ImportError:
        return {"error": "psutil not available"}
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return {"error": str(e)} 