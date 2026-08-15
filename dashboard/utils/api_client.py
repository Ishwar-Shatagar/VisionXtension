import requests
from typing import Dict, Any, List, Optional

BACKEND_URL = "http://127.0.0.1:8000"


class APIClient:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url.rstrip("/")

    def check_health(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/health", timeout=3)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {"status": "offline"}

    def get_activities(self, limit: int = 100, category: Optional[str] = None) -> List[Dict[str, Any]]:
        try:
            params = {"limit": limit}
            if category and category != "All":
                params["category"] = category
            r = requests.get(f"{self.base_url}/api/v1/activities", params=params, timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return []

    def get_sessions(self) -> List[Dict[str, Any]]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/sessions", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return []

    def get_daily_statistics(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/statistics/daily", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def get_weekly_statistics(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/statistics/weekly", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def get_insights(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/insights", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def get_privacy_settings(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/privacy", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def get_browser_state(self) -> Dict[str, Any]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/browser/state", timeout=3)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def get_tab_intelligence(self) -> List[Dict[str, Any]]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/intelligence/tabs", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return []

    def get_live_feed(self, limit: int = 20) -> List[Dict[str, Any]]:
        try:
            r = requests.get(f"{self.base_url}/api/v1/activities/live-feed", params={"limit": limit}, timeout=3)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return []

    def update_privacy_settings(self, settings_dict: Dict[str, Any]) -> Dict[str, Any]:
        try:
            r = requests.put(f"{self.base_url}/api/v1/privacy", json=settings_dict, timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {}

    def delete_all_activities(self) -> bool:
        try:
            r = requests.delete(f"{self.base_url}/api/v1/activities", timeout=5)
            return r.status_code == 200
        except Exception:
            return False


api_client = APIClient()
