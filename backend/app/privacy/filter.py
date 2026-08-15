import json
import re
from typing import List
from backend.app.config import settings


class PrivacyFilter:
    def __init__(self, excluded_domains: List[str] = None):
        if excluded_domains is None:
            self.excluded_domains = settings.EXCLUDED_DOMAINS_DEFAULT
        else:
            self.excluded_domains = excluded_domains
            
        self.sensitive_keywords = [
            "login", "signin", "auth", "password", "checkout", "bank",
            "account", "payment", "card", "billing", "token", "secret"
        ]

    def is_domain_excluded(self, domain: str) -> bool:
        """Check if a domain matches the exclusion list."""
        if not domain:
            return False
            
        domain_clean = domain.lower().strip()
        for excluded in self.excluded_domains:
            excluded_clean = excluded.lower().strip()
            if domain_clean == excluded_clean or domain_clean.endswith("." + excluded_clean):
                return True
        return False

    def contains_sensitive_path(self, url: str) -> bool:
        """Check if URL contains sensitive query params or auth paths."""
        if not url:
            return False
            
        url_lower = url.lower()
        for kw in self.sensitive_keywords:
            if kw in url_lower:
                return True
        return False

    def sanitize_url(self, url: str) -> str:
        """Strip query parameters and sensitive URL fragments."""
        if not url:
            return ""
        # Remove query parameters (anything after ?)
        clean_url = url.split("?")[0].split("#")[0]
        return clean_url

    def should_block_screenshot(self, domain: str, url: str = None) -> bool:
        """Determine whether screenshot capture should be prohibited."""
        if self.is_domain_excluded(domain):
            return True
        if url and self.contains_sensitive_path(url):
            return True
        return False


privacy_filter_instance = PrivacyFilter()
