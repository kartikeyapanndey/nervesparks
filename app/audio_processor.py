"""
Audio Processing Module for Podcast RAG System
Handles audio preprocessing, transcription, and speaker diarization
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import numpy as np
import librosa
import soundfile as sf
from pydub import AudioSegment
import whisper
# Make speaker diarization optional to speed up setup and avoid heavy deps on Windows
try:
    from pyannote.audio import Pipeline  # type: ignore
    from pyannote.audio.pipelines.utils.hook import ProgressHook  # type: ignore
    _PYANNOTE_AVAILABLE = True
except Exception:  # ImportError or other issues
    Pipeline = None  # type: ignore
    ProgressHook = None  # type: ignore
    _PYANNOTE_AVAILABLE = False
import torch
from config import (
    AUDIO_CONFIG, WHISPER_CONFIG, DIARIZATION_CONFIG, 
    AUDIO_DIR, TRANSCRIPTS_DIR, API_CONFIG
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handles audio processing, transcription, and speaker diarization"""
    
    def __init__(self):
        self.whisper_model = None
        self.diarization_pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
    def load_models(self):
        """Load Whisper and diarization models"""
        try:
            logger.info("Loading Whisper model...")
            self.whisper_model = whisper.load_model(WHISPER_CONFIG["model_name"])
            # Load diarization only if available and token provided
            if _PYANNOTE_AVAILABLE and API_CONFIG.get("huggingface_token"):
                try:
                    logger.info("Loading diarization pipeline...")
                    self.diarization_pipeline = Pipeline.from_pretrained(
                        "pyannote/speaker-diarization-3.1",
                        use_auth_token=API_CONFIG["huggingface_token"]
                    )
                    self.diarization_pipeline.to(torch.device(self.device))
                except Exception as diar_err:
                    logger.warning(f"Diarization unavailable ({diar_err}). Continuing without it.")
                    self.diarization_pipeline = None
            
            logger.info("Models loaded successfully")
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise
    
    def preprocess_audio(self, audio_path: str) -> str:
        """Preprocess audio file for better transcription quality"""
        try:
            logger.info(f"Preprocessing audio: {audio_path}")
            
            # Load audio
            audio = AudioSegment.from_file(audio_path)
            
            # Convert to mono if stereo
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Normalize audio
            if AUDIO_CONFIG["normalize_audio"]:
                audio = audio.normalize()
            
            # Set sample rate
            audio = audio.set_frame_rate(AUDIO_CONFIG["sample_rate"])
            
            # Apply noise reduction if enabled
            if AUDIO_CONFIG["noise_reduction"]:
                # Simple noise reduction using librosa
                y, sr = librosa.load(audio_path, sr=AUDIO_CONFIG["sample_rate"])
                y_reduced = librosa.effects.preemphasis(y)
                
                # Save processed audio
                processed_path = audio_path.replace(".", "_processed.")
                sf.write(processed_path, y_reduced, sr)
                return processed_path
            
            # Save processed audio
            processed_path = audio_path.replace(".", "_processed.")
            audio.export(processed_path, format="wav")
            
            logger.info(f"Audio preprocessing completed: {processed_path}")
            return processed_path
            
        except Exception as e:
            logger.error(f"Error preprocessing audio: {e}")
            return audio_path
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """Transcribe audio using Whisper"""
        try:
            logger.info(f"Transcribing audio: {audio_path}")
            
            if not self.whisper_model:
                self.load_models()
            
            # Transcribe with Whisper
            result = self.whisper_model.transcribe(
                audio_path,
                language=WHISPER_CONFIG["language"],
                task=WHISPER_CONFIG["task"],
                temperature=WHISPER_CONFIG["temperature"],
                best_of=WHISPER_CONFIG["best_of"],
                beam_size=WHISPER_CONFIG["beam_size"],
                patience=WHISPER_CONFIG["patience"],
                length_penalty=WHISPER_CONFIG["length_penalty"],
                suppress_tokens=WHISPER_CONFIG["suppress_tokens"],
                initial_prompt=WHISPER_CONFIG["initial_prompt"],
                condition_on_previous_text=WHISPER_CONFIG["condition_on_previous_text"],
                temperature_increment_on_fallback=WHISPER_CONFIG["temperature_increment_on_fallback"],
                compression_ratio_threshold=WHISPER_CONFIG["compression_ratio_threshold"],
                logprob_threshold=WHISPER_CONFIG["logprob_threshold"],
                no_speech_threshold=WHISPER_CONFIG["no_speech_threshold"],
            )
            
            logger.info("Transcription completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            raise
    
    def perform_speaker_diarization(self, audio_path: str) -> Dict:
        """Perform speaker diarization using pyannote.audio"""
        try:
            logger.info(f"Performing speaker diarization: {audio_path}")
            
            if not self.diarization_pipeline or not _PYANNOTE_AVAILABLE:
                logger.warning("Diarization pipeline not available, skipping speaker identification")
                return {}
            
            # Perform diarization
            hook = ProgressHook() if ProgressHook else None
            diarization = self.diarization_pipeline(
                audio_path,
                min_speakers=DIARIZATION_CONFIG["min_speakers"],
                max_speakers=DIARIZATION_CONFIG["max_speakers"],
                hook=hook
            )
            
            # Extract speaker segments
            speaker_segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                speaker_segments.append({
                    "speaker": speaker,
                    "start": turn.start,
                    "end": turn.end,
                    "duration": turn.end - turn.start
                })
            
            logger.info(f"Speaker diarization completed: {len(speaker_segments)} segments found")
            return {"speaker_segments": speaker_segments}
            
        except Exception as e:
            logger.error(f"Error performing speaker diarization: {e}")
            return {}
    
    def chunk_audio_by_speakers(self, transcription: Dict, diarization: Dict) -> List[Dict]:
        """Chunk audio by speaker segments with timestamps"""
        try:
            logger.info("Chunking audio by speaker segments")
            
            chunks = []
            speaker_segments = diarization.get("speaker_segments", [])
            
            if not speaker_segments:
                # If no diarization, create single chunk
                chunks.append({
                    "speaker": "Unknown",
                    "start_time": 0,
                    "end_time": transcription.get("duration", 0),
                    "text": transcription.get("text", ""),
                    "segments": transcription.get("segments", [])
                })
                return chunks
            
            # Group transcription segments by speaker
            for speaker_seg in speaker_segments:
                speaker_text = []
                speaker_segments_list = []
                
                for seg in transcription.get("segments", []):
                    seg_start = seg.get("start", 0)
                    seg_end = seg.get("end", 0)
                    
                    # Check if segment overlaps with speaker segment
                    if (seg_start < speaker_seg["end"] and seg_end > speaker_seg["start"]):
                        speaker_text.append(seg.get("text", ""))
                        speaker_segments_list.append(seg)
                
                if speaker_text:
                    chunks.append({
                        "speaker": speaker_seg["speaker"],
                        "start_time": speaker_seg["start"],
                        "end_time": speaker_seg["end"],
                        "text": " ".join(speaker_text),
                        "segments": speaker_segments_list
                    })
            
            logger.info(f"Created {len(chunks)} speaker-based chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking audio by speakers: {e}")
            return []
    
    def process_episode(self, audio_path: str, episode_name: str) -> Dict:
        """Complete processing pipeline for a podcast episode"""
        try:
            logger.info(f"Processing episode: {episode_name}")
            
            # Preprocess audio
            processed_audio_path = self.preprocess_audio(audio_path)
            
            # Transcribe audio
            transcription = self.transcribe_audio(processed_audio_path)
            
            # Perform speaker diarization
            diarization = self.perform_speaker_diarization(processed_audio_path)
            
            # Chunk by speakers
            chunks = self.chunk_audio_by_speakers(transcription, diarization)
            
            # Create episode data
            episode_data = {
                "episode_name": episode_name,
                "audio_path": audio_path,
                "duration": transcription.get("duration", 0),
                "language": transcription.get("language", "unknown"),
                "transcription": transcription,
                "diarization": diarization,
                "chunks": chunks,
                "processed_at": str(np.datetime64('now'))
            }
            
            # Save transcript
            transcript_path = TRANSCRIPTS_DIR / f"{episode_name}.json"
            with open(transcript_path, 'w', encoding='utf-8') as f:
                json.dump(episode_data, f, indent=2, ensure_ascii=False)
            
            # Clean up processed audio
            if processed_audio_path != audio_path and os.path.exists(processed_audio_path):
                os.remove(processed_audio_path)
            
            logger.info(f"Episode processing completed: {episode_name}")
            return episode_data
            
        except Exception as e:
            logger.error(f"Error processing episode {episode_name}: {e}")
            raise
    
    def get_episode_info(self, episode_path: str) -> Dict:
        """Get basic information about an audio episode"""
        try:
            audio = AudioSegment.from_file(episode_path)
            duration = len(audio) / 1000  # Convert to seconds
            
            return {
                "filename": Path(episode_path).name,
                "duration": duration,
                "channels": audio.channels,
                "sample_rate": audio.frame_rate,
                "file_size": os.path.getsize(episode_path)
            }
        except Exception as e:
            logger.error(f"Error getting episode info: {e}")
            return {} 