"""
politeness.py
Depends on: requests (stdlib urllib.robotparser)
"""

import time
import requests
import logging
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from core.exceptions import RobotsTxtError, HTTPError, TimeoutError, ValidationError
from core.settings import get_settings

logger = logging.getLogger(__name__)

_last_request_time = {}
_robots_cache = {}

def _user_agent() -> str:
    return get_settings().USER_AGENT

def _request_headers() -> dict:
    """Headers for politeness-layer requests: configured UA plus any
    EXTRA_HTTP_HEADERS the user pasted in for Cloudflare bypass."""
    settings = get_settings()
    headers = {"User-Agent": settings.USER_AGENT}
    if isinstance(settings.EXTRA_HTTP_HEADERS, dict):
        headers.update(settings.EXTRA_HTTP_HEADERS)
    return headers

def _domain_of(url: str) -> str:
    """Extract domain from URL."""
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            raise ValidationError(f"Invalid URL: {url}")
        return parsed.netloc
    except Exception as e:
        logger.error(f"Failed to parse URL {url}: {e}")
        raise ValidationError(f"Invalid URL: {url}") from e

def _get_robot_parser(domain: str) -> RobotFileParser:
    """Get or create cached robots.txt parser for domain."""
    if domain not in _robots_cache:
        rp = RobotFileParser()
        rp.set_url(f"https://{domain}/robots.txt")
        try:
            # rp.read() fetches with urllib's default UA, which Cloudflare
            # fronts answer 403 — and robotparser reads a 403 robots.txt as
            # disallow_all, blocking the whole domain regardless of the
            # file's real rules. Fetch with our UA and mirror read()'s
            # status semantics: parse on success, disallow on 401/403,
            # allow on other 4xx; 5xx stays fail-closed (unparsed parser).
            resp = requests.get(
                rp.url, headers=_request_headers(), timeout=10)
            if resp.status_code in (401, 403):
                rp.disallow_all = True
            elif 400 <= resp.status_code < 500:
                rp.allow_all = True
            elif resp.status_code < 400:
                rp.parse(resp.text.splitlines())
            logger.debug(f"Loaded robots.txt for {domain}")
        except Exception as e:
            logger.warning(f"Failed to fetch robots.txt for {domain}: {e}. Failing open.")
            # Fail open but stay conservative elsewhere
            rp.allow_all = True
        _robots_cache[domain] = rp
    return _robots_cache[domain]

def is_allowed(url: str) -> bool:
    """Check if URL is allowed by robots.txt."""
    try:
        domain = _domain_of(url)
        rp = _get_robot_parser(domain)
        allowed = rp.can_fetch(_user_agent(), url)
        if not allowed:
            logger.info(f"robots.txt disallows {url}")
        return allowed
    except ValidationError:
        return False
    except Exception as e:
        logger.error(f"Error checking robots.txt for {url}: {e}")
        return False

def polite_get(url: str, timeout: int = 15) -> requests.Response | None:
    """Make a rate-limited HTTP request with robots.txt compliance."""
    try:
        domain = _domain_of(url)
    except ValidationError:
        return None

    if not is_allowed(url):
        return None

    # Rate limiting
    try:
        last = _last_request_time.get(domain, 0)
        wait = get_settings().MIN_DELAY_SECONDS - (time.time() - last)
        if wait > 0:
            logger.debug(f"Rate limiting: waiting {wait:.2f}s for {domain}")
            time.sleep(wait)
    except Exception as e:
        logger.warning(f"Rate limiting error for {domain}: {e}")

    # Make request
    try:
        resp = requests.get(url, headers=_request_headers(), timeout=timeout)
        resp.raise_for_status()
        _last_request_time[domain] = time.time()
        logger.debug(f"Successfully fetched {url} (status: {resp.status_code})")
        return resp
    except requests.Timeout as e:
        logger.error(f"Timeout fetching {url}: {e}")
        return None
    except requests.HTTPError as e:
        logger.error(f"HTTP error fetching {url}: {e}")
        return None
    except requests.RequestException as e:
        logger.error(f"Request failed for {url}: {e}")
        return None
