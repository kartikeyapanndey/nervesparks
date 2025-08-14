"""
Basic tests for the Audio-to-Text RAG System
"""

import unittest
import tempfile
import os
from pathlib import Path
import sys

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

from rag_system import RAGSystem
from utils import format_time, format_timestamp, sanitize_filename, create_episode_name

class TestRAGSystem(unittest.TestCase):
    """Test cases for the RAG system"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.rag_system = RAGSystem()
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_rag_system_initialization(self):
        """Test RAG system initialization"""
        self.assertIsNotNone(self.rag_system.embedding_model)
        self.assertIsNotNone(self.rag_system.vector_db)
        self.assertIsNotNone(self.rag_system.collection)
    
    def test_text_chunking(self):
        """Test text chunking functionality"""
        test_text = "This is a test text that should be chunked into smaller pieces. " * 10
        metadata = {"test": "data"}
        
        chunks = self.rag_system.chunk_text(test_text, metadata)
        
        self.assertIsInstance(chunks, list)
        self.assertGreater(len(chunks), 0)
        
        for chunk in chunks:
            self.assertIn("text", chunk)
            self.assertIn("metadata", chunk)
            self.assertIsInstance(chunk["text"], str)
            self.assertIsInstance(chunk["metadata"], dict)
    
    def test_embedding_creation(self):
        """Test embedding creation"""
        test_texts = ["This is a test sentence.", "This is another test sentence."]
        
        embeddings = self.rag_system.create_embeddings(test_texts)
        
        self.assertIsInstance(embeddings, list)
        self.assertEqual(len(embeddings), len(test_texts))
        
        for embedding in embeddings:
            self.assertIsInstance(embedding, list)
            self.assertGreater(len(embedding), 0)
    
    def test_search_functionality(self):
        """Test search functionality"""
        # First, add some test data
        test_episode_data = {
            "episode_name": "test_episode",
            "chunks": [
                {
                    "text": "This is a test about artificial intelligence and machine learning.",
                    "speaker": "Speaker1",
                    "start_time": 0,
                    "end_time": 10
                },
                {
                    "text": "Machine learning is a subset of artificial intelligence.",
                    "speaker": "Speaker2",
                    "start_time": 10,
                    "end_time": 20
                }
            ],
            "duration": 20,
            "language": "en",
            "processed_at": "2024-01-01"
        }
        
        # Index the test episode
        success = self.rag_system.index_episode(test_episode_data)
        self.assertTrue(success)
        
        # Test search
        results = self.rag_system.search_episodes("artificial intelligence", top_k=5)
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # Check result structure
        for result in results:
            self.assertIn("id", result)
            self.assertIn("text", result)
            self.assertIn("metadata", result)
            self.assertIn("similarity_score", result)
    
    def test_episode_summary(self):
        """Test episode summary functionality"""
        # Add test episode first
        test_episode_data = {
            "episode_name": "test_episode_summary",
            "chunks": [
                {
                    "text": "Test content",
                    "speaker": "Speaker1",
                    "start_time": 0,
                    "end_time": 10
                }
            ],
            "duration": 10,
            "language": "en",
            "processed_at": "2024-01-01"
        }
        
        self.rag_system.index_episode(test_episode_data)
        
        # Get summary
        summary = self.rag_system.get_episode_summary("test_episode_summary")
        
        self.assertIsInstance(summary, dict)
        self.assertIn("episode_name", summary)
        self.assertIn("total_chunks", summary)
        self.assertIn("total_duration", summary)
        self.assertIn("speakers", summary)
    
    def test_search_statistics(self):
        """Test search statistics"""
        stats = self.rag_system.get_search_statistics()
        
        self.assertIsInstance(stats, dict)
        self.assertIn("total_chunks", stats)
        self.assertIn("total_episodes", stats)

class TestUtils(unittest.TestCase):
    """Test cases for utility functions"""
    
    def test_format_time(self):
        """Test time formatting"""
        self.assertEqual(format_time(30), "30.0s")
        self.assertEqual(format_time(90), "1m 30s")
        self.assertEqual(format_time(3665), "1h 1m 5s")
    
    def test_format_timestamp(self):
        """Test timestamp formatting"""
        self.assertEqual(format_timestamp(65), "01:05")
        self.assertEqual(format_timestamp(3665), "01:01:05")
    
    def test_sanitize_filename(self):
        """Test filename sanitization"""
        self.assertEqual(sanitize_filename("test<file>.mp3"), "test_file_.mp3")
        self.assertEqual(sanitize_filename("normal_file.mp3"), "normal_file.mp3")
    
    def test_create_episode_name(self):
        """Test episode name creation"""
        self.assertEqual(create_episode_name("test_episode.mp3"), "Test Episode")
        self.assertEqual(create_episode_name("my-podcast-episode.wav"), "My Podcast Episode")

if __name__ == "__main__":
    unittest.main() 