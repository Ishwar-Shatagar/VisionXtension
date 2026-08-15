from abc import ABC, abstractmethod
from typing import Dict, Any, List
from backend.app.models.models import ActivityCategory


class AIProvider(ABC):

    @abstractmethod
    def analyze_image(self, image_bytes: bytes, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze a screenshot image byte buffer and return contextual visual metadata."""
        pass

    @abstractmethod
    def classify_activity(self, domain: str, title: str = "", ocr_text: str = "") -> Dict[str, Any]:
        """Classify browser activity into standard categories based on available text signals."""
        pass

    @abstractmethod
    def summarize_session(self, activities: List[Dict[str, Any]]) -> str:
        """Generate a natural language summary for a group of session activities."""
        pass
