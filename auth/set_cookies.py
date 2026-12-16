"""
set_cookies.py
Helper to parse a curl -b cookie string and save it to config.py.
"""

import re
import sys
from pathlib import Path


def parse_cookie_string(cookie_string: str) -> dict:
    """Parse a semicolon-separated cookie string into a dictionary."""
    cookies = {}
    for item in cookie_string.split('; '):
        if not item:
            continue
        if '=' in item:
            key, value = item.split('=', 1)
            cookies[key.strip()] = value.strip()
    return cookies


def update_config_cookies(cookies: dict, config_path: str = None):
    """Update NOVELUPDATES_COOKIES in the root config.py the app reads."""
    if config_path is None:
        config_path = str(Path(__file__).resolve().parents[1] / "config.py")
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"{config_path} not found")

    content = config_file.read_text()

    # Build cookie dict string
    lines = ["NOVELUPDATES_COOKIES = {"]
    for key, value in cookies.items():
        # Escape backslashes and quotes for Python string literal
        safe_value = value.replace('\\', '\\\\').replace('"', '\\"')
        lines.append(f'    "{key}": "{safe_value}",')
    lines.append("}")

    cookie_block = "\n".join(lines)

    # Replace the existing assignment — a dict literal (possibly multi-line)
    # or None — not just the line the key starts on.
    pattern = r'^NOVELUPDATES_COOKIES\s*=\s*(\{.*?\}|None)'
    new_content, count = re.subn(
        pattern, lambda m: cookie_block, content,
        count=1, flags=re.MULTILINE | re.DOTALL)

    if count == 0:
        # No existing assignment — append one.
        new_content = content.rstrip() + "\n\n" + cookie_block + "\n"

    config_file.write_text(new_content)
    print(f"Updated NOVELUPDATES_COOKIES in {config_path} ({len(cookies)} cookies)")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cookie_string = sys.argv[1]
    else:
        cookie_string = sys.stdin.read().strip()
    
    if not cookie_string:
        print("Usage: python3 set_cookies.py 'cookie1=value1; cookie2=value2'")
        sys.exit(1)
    
    cookies = parse_cookie_string(cookie_string)
    update_config_cookies(cookies)
