from backend.app.privacy.filter import PrivacyFilter


def test_privacy_filter_excluded_domains():
    pf = PrivacyFilter(excluded_domains=["bank.com", "paypal.com"])
    
    assert pf.is_domain_excluded("bank.com") is True
    assert pf.is_domain_excluded("sub.bank.com") is True
    assert pf.is_domain_excluded("paypal.com") is True
    assert pf.is_domain_excluded("github.com") is False


def test_privacy_filter_sensitive_urls():
    pf = PrivacyFilter(excluded_domains=["bank.com"])
    
    assert pf.contains_sensitive_path("https://example.com/login") is True
    assert pf.contains_sensitive_path("https://example.com/checkout?token=123") is True
    assert pf.contains_sensitive_path("https://example.com/docs") is False


def test_url_sanitization():
    pf = PrivacyFilter()
    clean = pf.sanitize_url("https://example.com/page?token=secret#section")
    assert clean == "https://example.com/page"
