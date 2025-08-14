"""
Evaluation script for the Audio-to-Text RAG System
"""

import json
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
from datetime import datetime

# Add the app directory to the path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

from rag_system import RAGSystem
from utils import evaluate_search_results, create_search_summary

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGEvaluator:
    """Evaluator for the RAG system performance"""
    
    def __init__(self):
        self.rag_system = RAGSystem()
        self.results = {}
    
    def evaluate_retrieval_accuracy(self, test_queries: List[Dict]) -> Dict:
        """Evaluate retrieval accuracy using test queries"""
        logger.info("Evaluating retrieval accuracy...")
        
        accuracy_metrics = {
            "total_queries": len(test_queries),
            "successful_queries": 0,
            "avg_precision": 0.0,
            "avg_recall": 0.0,
            "avg_f1_score": 0.0,
            "avg_similarity": 0.0,
            "query_results": []
        }
        
        for query_data in test_queries:
            query = query_data["query"]
            expected_keywords = query_data.get("expected_keywords", [])
            
            try:
                # Perform search
                start_time = time.time()
                results = self.rag_system.search_episodes(query, top_k=10)
                search_time = time.time() - start_time
                
                if results:
                    accuracy_metrics["successful_queries"] += 1
                    
                    # Evaluate results
                    evaluation = evaluate_search_results(query, results)
                    
                    # Calculate precision and recall based on expected keywords
                    precision, recall = self._calculate_precision_recall(
                        results, expected_keywords
                    )
                    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                    
                    query_result = {
                        "query": query,
                        "results_count": len(results),
                        "search_time": search_time,
                        "avg_similarity": evaluation.get("avg_similarity", 0.0),
                        "precision": precision,
                        "recall": recall,
                        "f1_score": f1_score,
                        "top_result": results[0] if results else None
                    }
                    
                    accuracy_metrics["query_results"].append(query_result)
                    accuracy_metrics["avg_precision"] += precision
                    accuracy_metrics["avg_recall"] += recall
                    accuracy_metrics["avg_f1_score"] += f1_score
                    accuracy_metrics["avg_similarity"] += evaluation.get("avg_similarity", 0.0)
                
            except Exception as e:
                logger.error(f"Error evaluating query '{query}': {e}")
        
        # Calculate averages
        if accuracy_metrics["successful_queries"] > 0:
            accuracy_metrics["avg_precision"] /= accuracy_metrics["successful_queries"]
            accuracy_metrics["avg_recall"] /= accuracy_metrics["successful_queries"]
            accuracy_metrics["avg_f1_score"] /= accuracy_metrics["successful_queries"]
            accuracy_metrics["avg_similarity"] /= accuracy_metrics["successful_queries"]
        
        return accuracy_metrics
    
    def evaluate_latency(self, test_queries: List[str], iterations: int = 5) -> Dict:
        """Evaluate system latency"""
        logger.info("Evaluating system latency...")
        
        latency_metrics = {
            "total_queries": len(test_queries) * iterations,
            "avg_search_time": 0.0,
            "min_search_time": float('inf'),
            "max_search_time": 0.0,
            "search_times": []
        }
        
        for query in test_queries:
            for _ in range(iterations):
                try:
                    start_time = time.time()
                    results = self.rag_system.search_episodes(query, top_k=5)
                    search_time = time.time() - start_time
                    
                    latency_metrics["search_times"].append(search_time)
                    latency_metrics["avg_search_time"] += search_time
                    latency_metrics["min_search_time"] = min(latency_metrics["min_search_time"], search_time)
                    latency_metrics["max_search_time"] = max(latency_metrics["max_search_time"], search_time)
                    
                except Exception as e:
                    logger.error(f"Error measuring latency for query '{query}': {e}")
        
        # Calculate average
        if latency_metrics["search_times"]:
            latency_metrics["avg_search_time"] /= len(latency_metrics["search_times"])
        
        return latency_metrics
    
    def evaluate_scalability(self, episode_counts: List[int]) -> Dict:
        """Evaluate system scalability with different episode counts"""
        logger.info("Evaluating system scalability...")
        
        scalability_metrics = {
            "episode_counts": episode_counts,
            "indexing_times": [],
            "search_times": [],
            "memory_usage": []
        }
        
        # Get current episodes
        current_episodes = self.rag_system.get_all_episodes()
        
        for count in episode_counts:
            try:
                # Measure indexing time (simulated)
                start_time = time.time()
                # In a real scenario, you would add episodes here
                indexing_time = time.time() - start_time
                
                # Measure search time
                start_time = time.time()
                results = self.rag_system.search_episodes("test query", top_k=5)
                search_time = time.time() - start_time
                
                # Measure memory usage (simulated)
                memory_usage = self._get_memory_usage()
                
                scalability_metrics["indexing_times"].append(indexing_time)
                scalability_metrics["search_times"].append(search_time)
                scalability_metrics["memory_usage"].append(memory_usage)
                
            except Exception as e:
                logger.error(f"Error evaluating scalability for {count} episodes: {e}")
        
        return scalability_metrics
    
    def evaluate_speaker_diarization(self, test_episodes: List[Dict]) -> Dict:
        """Evaluate speaker diarization accuracy"""
        logger.info("Evaluating speaker diarization...")
        
        diarization_metrics = {
            "total_episodes": len(test_episodes),
            "avg_speakers_detected": 0.0,
            "speaker_consistency": 0.0,
            "episode_results": []
        }
        
        for episode_data in test_episodes:
            try:
                episode_name = episode_data["episode_name"]
                expected_speakers = episode_data.get("expected_speakers", [])
                
                # Get episode summary
                summary = self.rag_system.get_episode_summary(episode_name)
                
                if summary:
                    detected_speakers = summary.get("speakers", [])
                    
                    # Calculate metrics
                    speakers_detected = len(detected_speakers)
                    consistency = self._calculate_speaker_consistency(detected_speakers, expected_speakers)
                    
                    episode_result = {
                        "episode_name": episode_name,
                        "detected_speakers": detected_speakers,
                        "expected_speakers": expected_speakers,
                        "speakers_detected": speakers_detected,
                        "consistency": consistency
                    }
                    
                    diarization_metrics["episode_results"].append(episode_result)
                    diarization_metrics["avg_speakers_detected"] += speakers_detected
                    diarization_metrics["speaker_consistency"] += consistency
                
            except Exception as e:
                logger.error(f"Error evaluating diarization for episode {episode_name}: {e}")
        
        # Calculate averages
        if diarization_metrics["total_episodes"] > 0:
            diarization_metrics["avg_speakers_detected"] /= diarization_metrics["total_episodes"]
            diarization_metrics["speaker_consistency"] /= diarization_metrics["total_episodes"]
        
        return diarization_metrics
    
    def generate_evaluation_report(self, output_path: str = None) -> Dict:
        """Generate comprehensive evaluation report"""
        logger.info("Generating evaluation report...")
        
        # Test queries for evaluation
        test_queries = [
            {"query": "artificial intelligence", "expected_keywords": ["ai", "intelligence", "machine"]},
            {"query": "machine learning", "expected_keywords": ["learning", "algorithm", "model"]},
            {"query": "data science", "expected_keywords": ["data", "analysis", "statistics"]},
            {"query": "podcast topics", "expected_keywords": ["podcast", "discussion", "conversation"]},
            {"query": "speaker insights", "expected_keywords": ["speaker", "opinion", "view"]}
        ]
        
        # Generate report
        report = {
            "evaluation_date": datetime.now().isoformat(),
            "system_info": self._get_system_info(),
            "retrieval_accuracy": self.evaluate_retrieval_accuracy(test_queries),
            "latency": self.evaluate_latency([q["query"] for q in test_queries]),
            "scalability": self.evaluate_scalability([1, 5, 10, 20]),
            "summary": {}
        }
        
        # Generate summary
        report["summary"] = {
            "overall_score": self._calculate_overall_score(report),
            "recommendations": self._generate_recommendations(report),
            "performance_grade": self._assign_performance_grade(report)
        }
        
        # Save report
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            logger.info(f"Evaluation report saved to {output_path}")
        
        return report
    
    def _calculate_precision_recall(self, results: List[Dict], expected_keywords: List[str]) -> Tuple[float, float]:
        """Calculate precision and recall for search results"""
        if not results or not expected_keywords:
            return 0.0, 0.0
        
        # Extract text from results
        result_texts = [r.get("text", "").lower() for r in results]
        
        # Count relevant results
        relevant_results = 0
        for text in result_texts:
            if any(keyword.lower() in text for keyword in expected_keywords):
                relevant_results += 1
        
        precision = relevant_results / len(results) if results else 0.0
        recall = relevant_results / len(expected_keywords) if expected_keywords else 0.0
        
        return precision, recall
    
    def _calculate_speaker_consistency(self, detected_speakers: List[str], expected_speakers: List[str]) -> float:
        """Calculate speaker consistency score"""
        if not detected_speakers or not expected_speakers:
            return 0.0
        
        # Simple overlap calculation
        detected_set = set(detected_speakers)
        expected_set = set(expected_speakers)
        
        intersection = detected_set.intersection(expected_set)
        union = detected_set.union(expected_set)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage (simulated)"""
        try:
            import psutil
            return psutil.virtual_memory().percent
        except ImportError:
            return 0.0
    
    def _get_system_info(self) -> Dict:
        """Get system information"""
        stats = self.rag_system.get_search_statistics()
        return {
            "total_episodes": stats.get("total_episodes", 0),
            "total_chunks": stats.get("total_chunks", 0),
            "total_duration": stats.get("total_duration", 0),
            "unique_speakers": stats.get("unique_speakers", 0)
        }
    
    def _calculate_overall_score(self, report: Dict) -> float:
        """Calculate overall system score"""
        accuracy = report["retrieval_accuracy"]
        latency = report["latency"]
        
        # Weighted scoring
        accuracy_score = (accuracy["avg_precision"] + accuracy["avg_recall"]) / 2
        latency_score = max(0, 1 - latency["avg_search_time"])  # Lower is better
        
        return (accuracy_score * 0.7) + (latency_score * 0.3)
    
    def _generate_recommendations(self, report: Dict) -> List[str]:
        """Generate recommendations based on evaluation results"""
        recommendations = []
        
        accuracy = report["retrieval_accuracy"]
        latency = report["latency"]
        
        if accuracy["avg_precision"] < 0.7:
            recommendations.append("Consider improving embedding model or chunking strategy")
        
        if accuracy["avg_recall"] < 0.6:
            recommendations.append("Increase search result diversity or adjust similarity threshold")
        
        if latency["avg_search_time"] > 2.0:
            recommendations.append("Optimize search performance or use caching")
        
        if accuracy["successful_queries"] < len(accuracy["total_queries"]):
            recommendations.append("Investigate failed queries and improve error handling")
        
        return recommendations
    
    def _assign_performance_grade(self, report: Dict) -> str:
        """Assign performance grade based on overall score"""
        score = report["summary"]["overall_score"]
        
        if score >= 0.9:
            return "A+"
        elif score >= 0.8:
            return "A"
        elif score >= 0.7:
            return "B+"
        elif score >= 0.6:
            return "B"
        elif score >= 0.5:
            return "C+"
        else:
            return "C"

def main():
    """Main evaluation function"""
    evaluator = RAGEvaluator()
    
    # Generate evaluation report
    report = evaluator.generate_evaluation_report("evaluation_report.json")
    
    # Print summary
    print("\n" + "="*50)
    print("EVALUATION SUMMARY")
    print("="*50)
    print(f"Overall Score: {report['summary']['overall_score']:.2f}")
    print(f"Performance Grade: {report['summary']['performance_grade']}")
    print(f"Retrieval Accuracy: {report['retrieval_accuracy']['avg_precision']:.2f}")
    print(f"Average Latency: {report['latency']['avg_search_time']:.2f}s")
    print("\nRecommendations:")
    for rec in report['summary']['recommendations']:
        print(f"• {rec}")
    print("="*50)

if __name__ == "__main__":
    main() 