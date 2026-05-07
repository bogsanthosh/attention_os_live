from typing import TypedDict, List, Dict, Any, Optional


class AttentionState(TypedDict):
    screen_text: str
    window_title: str
    recent_events: List[Dict[str, Any]]
    detected_patterns: List[Dict[str, Any]]
    intent: Optional[str]
    suggestion: Optional[str]
    confidence_score: float
    trace: List[Dict[str, Any]]