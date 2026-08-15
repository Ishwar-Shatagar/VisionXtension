from typing import List, Dict, Any


class AnomalyEngine:
    """Detects statistical deviations in daily category distribution relative to baseline."""

    def detect_anomalies(
        self,
        today_category_seconds: Dict[str, int],
        historical_baseline_seconds: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        anomalies = []

        for category, current_secs in today_category_seconds.items():
            baseline_secs = historical_baseline_seconds.get(category, 0.0)
            if baseline_secs > 0:
                ratio = current_secs / baseline_secs
                if ratio >= 2.5 and current_secs >= 1800:  # 2.5x higher and at least 30 mins
                    anomalies.append({
                        "category": category,
                        "type": "Spike in Usage",
                        "description": (
                            f"Activity in '{category}' ({current_secs // 60}m) is significantly "
                            f"higher than your typical daily average ({int(baseline_secs // 60)}m)."
                        ),
                        "severity": "WARNING"
                    })
        return anomalies


anomaly_engine = AnomalyEngine()
