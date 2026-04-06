import time
from typing import Dict, Any, List
from src.telemetry.logger import logger

class PerformanceTracker:
    """
    Tracking industry-standard metrics for LLMs.
    """
    def __init__(self, metrics_file: str = "logs/metrics_telemetry.jsonl"):
        self.session_metrics = []
        self.metrics_file = metrics_file
        
        import os
        os.makedirs(os.path.dirname(self.metrics_file) or ".", exist_ok=True)

    def track_request(self, provider: str, model: str, usage: Dict[str, int], latency_ms: int):
        """
        Logs a single request metric to our telemetry and saves to a file.
        """
        metric = {
            "provider": provider,
            "model": model,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0),
            "latency_ms": latency_ms,
            "cost_estimate": self._calculate_cost(model, usage), # Mock cost calculation
            "timestamp": time.time()
        }
        self.session_metrics.append(metric)
        logger.log_event("LLM_METRIC", metric)
        
        # Explicitly save telemetry to file
        import json
        try:
            with open(self.metrics_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(metric) + "\n")
        except Exception as e:
            logger.error(f"Failed to write telemetry metric: {e}")

    def _calculate_cost(self, model: str, usage: Dict[str, int]) -> float:
        """
        TODO: Implement real pricing logic.
        For now, returns a dummy constant.
        """
        return (usage.get("total_tokens", 0) / 1000) * 0.01

# Global tracker instance
tracker = PerformanceTracker()
