"""
RAG System Module for Podcast Search
Handles text chunking, embeddings, vector storage, and retrieval
"""

import json
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from config import RAG_CONFIG, VECTOR_DB_CONFIG, EMBEDDINGS_DIR

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGSystem:
    """RAG system for podcast episode search and retrieval"""
    
    def __init__(self):
        self.embedding_model = None
        self.vector_db = None
        self.collection = None
        self.initialize_system()
    
    def initialize_system(self):
        """Initialize the RAG system components"""
        try:
            logger.info("Initializing RAG system...")
            
            # Load embedding model
            self.embedding_model = SentenceTransformer(RAG_CONFIG["embedding_model"])
            
            # Initialize vector database
            self.vector_db = chromadb.PersistentClient(
                path=VECTOR_DB_CONFIG["persist_directory"],
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.vector_db.get_collection(
                    name=VECTOR_DB_CONFIG["collection_name"]
                )
                logger.info("Loaded existing collection")
            except:
                self.collection = self.vector_db.create_collection(
                    name=VECTOR_DB_CONFIG["collection_name"],
                    metadata={"description": "Podcast episode chunks for semantic search"}
                )
                logger.info("Created new collection")
            
            logger.info("RAG system initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing RAG system: {e}")
            raise
    
    def chunk_text(self, text: str, metadata: Dict) -> List[Dict]:
        """Chunk text into smaller segments for better retrieval"""
        try:
            chunks = []
            chunk_size = RAG_CONFIG["chunk_size"]
            chunk_overlap = RAG_CONFIG["chunk_overlap"]
            
            # Simple character-based chunking
            for i in range(0, len(text), chunk_size - chunk_overlap):
                chunk_text = text[i:i + chunk_size]
                
                if len(chunk_text.strip()) < 50:  # Skip very short chunks
                    continue
                
                chunk_data = {
                    "text": chunk_text.strip(),
                    "start_char": i,
                    "end_char": min(i + chunk_size, len(text)),
                    "metadata": metadata.copy()
                }
                chunks.append(chunk_data)
            
            logger.info(f"Created {len(chunks)} text chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text: {e}")
            return []
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for text chunks"""
        try:
            logger.info(f"Creating embeddings for {len(texts)} texts")
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            return embeddings.tolist()
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            raise
    
    def index_episode(self, episode_data: Dict) -> bool:
        """Index a podcast episode in the vector database"""
        try:
            logger.info(f"Indexing episode: {episode_data['episode_name']}")
            
            # Extract chunks from episode
            chunks = episode_data.get("chunks", [])
            if not chunks:
                logger.warning(f"No chunks found for episode: {episode_data['episode_name']}")
                return False
            
            # Prepare data for indexing
            texts = []
            metadatas = []
            ids = []
            
            for i, chunk in enumerate(chunks):
                # Create chunk text
                chunk_text = chunk.get("text", "")
                if not chunk_text.strip():
                    continue
                
                # Create metadata
                metadata = {
                    "episode_name": episode_data["episode_name"],
                    "speaker": chunk.get("speaker", "Unknown"),
                    "start_time": chunk.get("start_time", 0),
                    "end_time": chunk.get("end_time", 0),
                    "duration": episode_data.get("duration", 0),
                    "language": episode_data.get("language", "unknown"),
                    "chunk_id": i,
                    "processed_at": episode_data.get("processed_at", "")
                }
                
                # Create unique ID
                chunk_id = f"{episode_data['episode_name']}_{i}"
                
                texts.append(chunk_text)
                metadatas.append(metadata)
                ids.append(chunk_id)
            
            if not texts:
                logger.warning(f"No valid texts found for episode: {episode_data['episode_name']}")
                return False
            
            # Create embeddings
            embeddings = self.create_embeddings(texts)
            
            # Add to vector database
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully indexed {len(texts)} chunks for episode: {episode_data['episode_name']}")
            return True
            
        except Exception as e:
            logger.error(f"Error indexing episode {episode_data['episode_name']}: {e}")
            return False
    
    def search_episodes(self, query: str, top_k: int = None, 
                       filter_metadata: Dict = None) -> List[Dict]:
        """Search for relevant content across podcast episodes"""
        try:
            logger.info(f"Searching for query: {query}")
            
            if top_k is None:
                top_k = RAG_CONFIG["top_k"]
            
            # Create query embedding
            query_embedding = self.embedding_model.encode([query])
            
            # Prepare where clause for filtering
            where_clause = None
            if filter_metadata:
                where_clause = filter_metadata
            
            # Search in vector database
            results = self.collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=top_k,
                where=where_clause,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            search_results = []
            for i in range(len(results["ids"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "similarity_score": 1 - results["distances"][0][i]  # Convert distance to similarity
                }
                search_results.append(result)
            
            # Filter by similarity threshold
            threshold = RAG_CONFIG["similarity_threshold"]
            search_results = [r for r in search_results if r["similarity_score"] >= threshold]
            
            logger.info(f"Found {len(search_results)} relevant results")
            return search_results
            
        except Exception as e:
            logger.error(f"Error searching episodes: {e}")
            return []
    
    def get_episode_summary(self, episode_name: str) -> Dict:
        """Get summary information for a specific episode"""
        try:
            # Search for all chunks from the episode
            results = self.collection.get(
                where={"episode_name": episode_name},
                include=["documents", "metadatas"]
            )
            
            if not results["ids"]:
                return {}
            
            # Calculate summary statistics
            total_chunks = len(results["ids"])
            total_duration = max([m.get("duration", 0) for m in results["metadatas"]])
            speakers = list(set([m.get("speaker", "Unknown") for m in results["metadatas"]]))
            
            # Get full text
            full_text = " ".join(results["documents"])
            
            summary = {
                "episode_name": episode_name,
                "total_chunks": total_chunks,
                "total_duration": total_duration,
                "speakers": speakers,
                "full_text": full_text,
                "chunks": []
            }
            
            # Add chunk details
            for i, metadata in enumerate(results["metadatas"]):
                summary["chunks"].append({
                    "text": results["documents"][i],
                    "speaker": metadata.get("speaker", "Unknown"),
                    "start_time": metadata.get("start_time", 0),
                    "end_time": metadata.get("end_time", 0)
                })
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting episode summary: {e}")
            return {}
    
    def get_all_episodes(self) -> List[str]:
        """Get list of all indexed episodes"""
        try:
            # Get all unique episode names
            results = self.collection.get(include=["metadatas"])
            episode_names = list(set([m.get("episode_name", "") for m in results["metadatas"]]))
            return [name for name in episode_names if name]
            
        except Exception as e:
            logger.error(f"Error getting all episodes: {e}")
            return []
    
    def delete_episode(self, episode_name: str) -> bool:
        """Delete an episode from the vector database"""
        try:
            logger.info(f"Deleting episode: {episode_name}")
            
            # Get all IDs for the episode
            results = self.collection.get(
                where={"episode_name": episode_name},
                include=["ids"]
            )
            
            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"Successfully deleted {len(results['ids'])} chunks for episode: {episode_name}")
                return True
            else:
                logger.warning(f"No chunks found for episode: {episode_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting episode {episode_name}: {e}")
            return False
    
    def get_search_statistics(self) -> Dict:
        """Get statistics about the indexed data"""
        try:
            results = self.collection.get(include=["metadatas"])
            
            if not results["metadatas"]:
                return {"total_chunks": 0, "total_episodes": 0}
            
            total_chunks = len(results["metadatas"])
            episode_names = list(set([m.get("episode_name", "") for m in results["metadatas"]]))
            total_episodes = len([name for name in episode_names if name])
            
            # Calculate total duration
            total_duration = sum([m.get("duration", 0) for m in results["metadatas"]])
            
            # Get unique speakers
            speakers = list(set([m.get("speaker", "Unknown") for m in results["metadatas"]]))
            
            return {
                "total_chunks": total_chunks,
                "total_episodes": total_episodes,
                "total_duration": total_duration,
                "unique_speakers": len(speakers),
                "speakers": speakers
            }
            
        except Exception as e:
            logger.error(f"Error getting search statistics: {e}")
            return {} 