import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
from config import SUMMARIES_FILE
from app.models import SummaryItem


class StorageService:
    """Service for storing and retrieving summaries in JSON format."""
    
    def __init__(self, storage_file: Path = SUMMARIES_FILE):
        self.storage_file = storage_file
        self._ensure_storage_file()
    
    def _ensure_storage_file(self):
        """Ensure the storage file exists with empty list if it doesn't."""
        if not self.storage_file.exists():
            self.storage_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
    
    def _load_summaries(self) -> List[Dict]:
        """Load all summaries from JSON file."""
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_summaries(self, summaries: List[Dict]):
        """Save summaries to JSON file."""
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump(summaries, f, ensure_ascii=False, indent=2)
    
    def save_summary(
        self,
        summary: str,
        input_type: str,
        original_text: Optional[str] = None
    ) -> str:
        """
        Save a summary to storage.
        
        Args:
            summary: The summary text
            input_type: Type of input ("text", "pdf", "image")
            original_text: Optional original text
            
        Returns:
            ID of the saved summary
        """
        summaries = self._load_summaries()
        
        summary_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        summary_item = {
            "id": summary_id,
            "summary": summary,
            "input_type": input_type,
            "timestamp": timestamp,
            "original_text": original_text
        }
        
        summaries.append(summary_item)
        self._save_summaries(summaries)
        
        return summary_id
    
    def get_summaries(self, limit: Optional[int] = None) -> List[SummaryItem]:
        """
        Get all summaries, optionally limited.
        
        Args:
            limit: Maximum number of summaries to return (None for all)
            
        Returns:
            List of SummaryItem objects
        """
        summaries = self._load_summaries()
        
        # Sort by timestamp (newest first)
        summaries.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        if limit:
            summaries = summaries[:limit]
        
        return [SummaryItem(**s) for s in summaries]
    
    def get_summary_by_id(self, summary_id: str) -> Optional[SummaryItem]:
        """
        Get a specific summary by ID.
        
        Args:
            summary_id: ID of the summary
            
        Returns:
            SummaryItem if found, None otherwise
        """
        summaries = self._load_summaries()
        
        for summary in summaries:
            if summary.get("id") == summary_id:
                return SummaryItem(**summary)
        
        return None


# Singleton instance
_storage_instance = None

def get_storage() -> StorageService:
    """Get or create storage service instance."""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = StorageService()
    return _storage_instance

