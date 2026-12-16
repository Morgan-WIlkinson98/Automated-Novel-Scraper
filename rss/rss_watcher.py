"""
rss_watcher.py
Depends on: feedparser, requests
    pip install feedparser requests
"""

import os
import feedparser
import logging
import time
import requests
import hashlib
from datetime import datetime
from pathlib import Path
from core.exceptions import DatabaseError, RSSFeedError, ValidationError
from core.database_manager import get_database_manager
from core.settings import get_settings

logger = logging.getLogger(__name__)

def _get_config():
    """Get current settings."""
    return get_settings()


def init_db(path="seen_entries.db"):
    """Initialize database for tracking seen RSS entries."""
    db_manager = get_database_manager()

    if db_manager.db_type == "firestore":
        from data import firestore_store
        return firestore_store.init_seen()

    # Only handle SQLite-specific initialization for backwards compatibility
    if os.getenv("DB_TYPE", "sqlite").lower() == "sqlite":
        try:
            import sqlite3
            conn = sqlite3.connect(path)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS seen_entries (
                    guid TEXT PRIMARY KEY,
                    link TEXT,
                    first_seen REAL
                )
            """)
            conn.commit()
            logger.info(f"Database initialized at {path}")
            return conn
        except Exception as e:
            logger.error(f"Failed to initialize database at {path}: {e}")
            raise DatabaseError(f"Failed to initialize database: {e}") from e
    else:
        # PostgreSQL table is created by the init script
        logger.info("Using PostgreSQL - seen_entries table created by initialization script")
        return db_manager


def is_new_entry(conn, guid: str) -> bool:
    """Check if an RSS entry has been processed before."""
    try:
        if not guid:
            raise ValidationError("GUID cannot be empty")
        
        db_manager = get_database_manager()

        if db_manager.db_type == "firestore":
            from data import firestore_store
            return firestore_store.is_new_entry(conn, guid)
        elif db_manager.db_type == "sqlite":
            cur = conn.execute("SELECT 1 FROM seen_entries WHERE guid = ?", (guid,))
            is_new = cur.fetchone() is None
        else:
            # PostgreSQL version
            with db_manager.connect() as pg_conn:
                cur = pg_conn.execute("SELECT 1 FROM seen_entries WHERE guid = %s", (guid,))
                is_new = cur.fetchone() is None
        
        logger.debug(f"Entry {guid} is_new={is_new}")
        return is_new
    except Exception as e:
        logger.error(f"Database error checking entry {guid}: {e}")
        raise DatabaseError(f"Failed to check entry: {e}") from e


def mark_seen(conn, guid: str, link: str):
    """Mark an RSS entry as processed in the database."""
    try:
        if not guid or not link:
            raise ValidationError("GUID and link cannot be empty")
        
        db_manager = get_database_manager()

        if db_manager.db_type == "firestore":
            from data import firestore_store
            return firestore_store.mark_seen(conn, guid, link)
        elif db_manager.db_type == "sqlite":
            conn.execute(
                "INSERT OR IGNORE INTO seen_entries (guid, link, first_seen) VALUES (?, ?, ?)",
                (guid, link, time.time()),
            )
            conn.commit()
        else:
            # PostgreSQL version
            with db_manager.connect() as pg_conn:
                pg_conn.execute(
                    "INSERT INTO seen_entries (guid, link, first_seen) VALUES (%s, %s, %s) ON CONFLICT (guid) DO NOTHING",
                    (guid, link, time.time()),
                )
                pg_conn.commit()
        
        logger.debug(f"Marked entry {guid} as seen")
    except Exception as e:
        logger.error(f"Failed to mark entry {guid} as seen: {e}")
        raise DatabaseError(f"Failed to mark entry: {e}") from e


def mark_failed(conn, guid: str, link: str, error: str = ""):
    """Record a failed processing attempt — firestore mode retries the
    entry until attempts hit MAX_ATTEMPTS; other backends leave it
    unseen so the next poll retries anyway. Returns the new attempt
    count in firestore mode, None otherwise."""
    try:
        db_manager = get_database_manager()
        if db_manager.db_type == "firestore":
            from data import firestore_store
            return firestore_store.mark_failed(conn, guid, link, error)
        logger.info(f"Entry {guid} failed; left unmarked for retry")
    except Exception as e:
        logger.error(f"Failed to record entry failure {guid}: {e}")
    return None


def _dead_attempts() -> int:
    """Retry cap after which an RSS entry counts as seen (firestore mode)."""
    try:
        from data import firestore_store
        return firestore_store.MAX_ATTEMPTS
    except Exception:
        return 3


def fetch_authenticated_feed(url: str) -> str:
    """Fetch RSS feed with authentication if credentials are provided."""
    try:
        config = _get_config()
        headers = {
            'User-Agent': config.USER_AGENT
        }
        if isinstance(config.EXTRA_HTTP_HEADERS, dict):
            headers.update(config.EXTRA_HTTP_HEADERS)

        # Use cookies if provided
        cookies = config.NOVELUPDATES_COOKIES if isinstance(config.NOVELUPDATES_COOKIES, dict) else None
        
        # Use basic auth if username/password provided
        auth = None
        if config.NOVELUPDATES_USERNAME and config.NOVELUPDATES_PASSWORD:
            auth = (config.NOVELUPDATES_USERNAME, config.NOVELUPDATES_PASSWORD)
            logger.info("Using username/password authentication for RSS feed")
        elif cookies:
            logger.info("Using cookie authentication for RSS feed")
        else:
            logger.info("Fetching RSS feed without authentication")
        
        response = requests.get(url, headers=headers, auth=auth, cookies=cookies, timeout=30)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logger.error(f"Failed to fetch RSS feed: {e}")
        raise RSSFeedError(f"Failed to fetch RSS feed: {e}") from e


def _get_rss_feeds_dir() -> Path:
    """Directory where raw RSS feed XML snapshots are stored."""
    shared_storage = os.getenv("SHARED_STORAGE_PATH")
    if shared_storage:
        feed_dir = Path(shared_storage) / "rss-feeds"
    else:
        settings = get_settings()
        feed_dir = Path(getattr(settings, 'EXPORT_DIR', 'exports')).parent / "rss_feeds"
    feed_dir.mkdir(parents=True, exist_ok=True)
    return feed_dir


def _get_xml_exports_dir() -> Path:
    """Directory where RSS feed XML exports are stored for catalog building."""
    shared_storage = os.getenv("SHARED_STORAGE_PATH")
    if shared_storage:
        xml_dir = Path(shared_storage) / "xml-exports"
    else:
        xml_dir = Path("data") / "xml_exports"
    xml_dir.mkdir(parents=True, exist_ok=True)
    return xml_dir


def _get_periodic_export_dir() -> Path:
    """Directory where periodic RSS feed XML exports are stored for user access."""
    shared_storage = os.getenv("SHARED_STORAGE_PATH")
    if shared_storage:
        periodic_dir = Path(shared_storage) / "exports" / "rss_exports"
    else:
        settings = get_settings()
        export_dir = Path(settings.EXPORT_DIR)
        periodic_dir = export_dir / "rss_exports"
    periodic_dir.mkdir(parents=True, exist_ok=True)
    return periodic_dir


def _get_content_hash(content: str) -> str:
    """Generate a hash of the content for duplicate detection."""
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def _is_duplicate_content(content: str, export_dir: Path) -> bool:
    """Check if content already exists in the export directory."""
    content_hash = _get_content_hash(content)
    
    # Check if any existing file has the same hash
    for existing_file in export_dir.glob("rss_export_*.xml"):
        try:
            existing_content = existing_file.read_text(encoding="utf-8")
            if _get_content_hash(existing_content) == content_hash:
                logger.debug(f"Duplicate content detected, skipping export (matches {existing_file.name})")
                return True
        except Exception as e:
            logger.warning(f"Error reading existing file {existing_file.name}: {e}")
            continue
    
    return False


def save_periodic_rss_export(content: str) -> Path:
    """Save RSS feed to periodic export directory with duplicate detection."""
    periodic_dir = _get_periodic_export_dir()
    
    # Skip if duplicate content
    if _is_duplicate_content(content, periodic_dir):
        logger.info("Skipping periodic RSS export - duplicate content")
        return None
    
    # Save with timestamp including microseconds for uniqueness
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    export_path = periodic_dir / f"rss_export_{timestamp}.xml"
    
    try:
        export_path.write_text(content, encoding="utf-8")
        logger.info(f"Saved periodic RSS export to {export_path}")
        return export_path
    except Exception as e:
        logger.error(f"Failed to save periodic RSS export: {e}")
        return None


# Track last periodic export time
_last_periodic_export_time = 0
_PERIODIC_EXPORT_INTERVAL = 15 * 60  # 15 minutes in seconds


def trigger_periodic_export(content: str) -> Path:
    """Force an immediate periodic export regardless of time interval."""
    return save_periodic_rss_export(content)


def save_raw_rss_feed(content: str) -> Path:
    """Archive the raw RSS feed XML with a timestamp and keep a latest.xml copy."""
    global _last_periodic_export_time
    
    feed_dir = _get_rss_feeds_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = feed_dir / f"feed_{timestamp}.xml"
    latest_path = feed_dir / "latest.xml"
    try:
        archive_path.write_text(content, encoding="utf-8")
        latest_path.write_text(content, encoding="utf-8")
        logger.info(f"Saved raw RSS feed to {archive_path} and {latest_path}")
    except Exception as e:
        logger.warning(f"Failed to save raw RSS feed: {e}")
    
    # Also save to xml_exports directory
    xml_exports_dir = _get_xml_exports_dir()
    xml_export_path = xml_exports_dir / f"feed_{timestamp}.xml"
    try:
        xml_export_path.write_text(content, encoding="utf-8")
        logger.info(f"Saved RSS feed export to {xml_export_path}")
    except Exception as e:
        logger.warning(f"Failed to save RSS feed export: {e}")
    
    # Check if it's time for periodic export to main export directory
    current_time = time.time()
    if current_time - _last_periodic_export_time >= _PERIODIC_EXPORT_INTERVAL:
        save_periodic_rss_export(content)
        _last_periodic_export_time = current_time
    
    return archive_path


def load_xml_exports(on_new_entry):
    """Load and process all XML files from the xml_exports directory."""
    xml_dir = _get_xml_exports_dir()
    
    if not xml_dir.exists():
        logger.info(f"XML exports directory does not exist: {xml_dir}")
        return
    
    xml_files = sorted(xml_dir.glob("*.xml"))
    
    if not xml_files:
        logger.info(f"No XML files found in {xml_dir}")
        return
    
    logger.info(f"Found {len(xml_files)} XML files in {xml_dir}")
    
    processed_count = 0
    for xml_file in xml_files:
        try:
            logger.info(f"Processing XML file: {xml_file.name}")
            content = xml_file.read_text(encoding="utf-8")
            
            # Parse the feed content
            feed = feedparser.parse(content)
            
            if feed.bozo:
                logger.warning(f"Feed parsing warning for {xml_file.name}: {feed.bozo_exception}")
            
            if not feed.entries:
                logger.warning(f"No entries found in {xml_file.name}")
                continue
            
            logger.info(f"Found {len(feed.entries)} entries in {xml_file.name}")
            
            for entry in feed.entries:
                try:
                    guid = getattr(entry, "id", entry.link)
                    if not guid:
                        logger.warning("Entry has no GUID or link, skipping")
                        continue
                    
                    # Process the entry (without database tracking since these are imports)
                    logger.info(f"Processing imported entry: {getattr(entry, 'title', 'unknown')}")
                    on_new_entry(entry, is_import=True)
                    processed_count += 1
                except Exception as e:
                    logger.error(f"Error processing entry from {xml_file.name}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Failed to process XML file {xml_file.name}: {e}")
            continue
    
    logger.info(f"Processed {processed_count} entries from XML exports")


def poll_once(conn, on_new_entry, deadline=None, on_dead_entry=None):
    """Perform a single polling iteration of the RSS feed.

    `deadline` (epoch seconds) bounds how long new-entry processing may
    run — checked between entries, so the expensive resolve+extract path
    can't starve the request-queue processing that runs after it in the
    same job.
    Entries not reached stay "new" and are picked up next run.

    `on_dead_entry(entry)` fires when an entry's retry budget just ran
    out — it will be treated as seen from now on, so this is the last
    chance to hand the series to the backfill queue for recovery."""
    try:
        config = _get_config()
        logger.info(f"Polling RSS feed: {config.RSS_FEED_URL}")
        
        # Fetch feed with authentication
        feed_content = fetch_authenticated_feed(config.RSS_FEED_URL)
        
        # Store the raw XML for UI inspection
        save_raw_rss_feed(feed_content)
        
        # Parse the feed content
        feed = feedparser.parse(feed_content)
        
        if feed.bozo:
            logger.warning(f"Feed parsing warning: {feed.bozo_exception}")
        
        if not feed.entries:
            logger.warning(f"No entries found in feed")
            return
        
        logger.info(f"Found {len(feed.entries)} entries in feed")
        
        processed_count = 0
        for entry in feed.entries:
            if deadline is not None and time.time() >= deadline:
                logger.info("RSS time budget exhausted — remaining "
                            "entries stay new for the next run")
                break
            try:
                guid = getattr(entry, "id", entry.link)
                if not guid:
                    logger.warning("Entry has no GUID or link, skipping")
                    continue
                
                if is_new_entry(conn, guid):
                    logger.info(f"Processing new entry: {getattr(entry, 'title', 'unknown')}")
                    try:
                        if on_new_entry(entry, is_import=False) is False:
                            raise RuntimeError("entry pipeline returned failure")
                        mark_seen(conn, guid, entry.link)
                        processed_count += 1
                    except Exception as e:
                        att = mark_failed(conn, guid, entry.link, str(e))
                        if att is not None and att >= _dead_attempts() \
                                and on_dead_entry is not None:
                            try:
                                on_dead_entry(entry)
                            except Exception as e2:
                                logger.warning(
                                    f"dead-entry callback failed for "
                                    f"{guid}: {e2}")
                        raise
            except Exception as e:
                logger.error(f"Error processing entry: {e}")
                continue
        
        logger.info(f"Processed {processed_count} new entries")
        
    except Exception as e:
        logger.error(f"Failed to poll RSS feed: {e}")
        raise RSSFeedError(f"RSS feed polling failed: {e}") from e


def run_forever(on_new_entry):
    """Run the RSS watcher in a continuous loop."""
    config = _get_config()
    logger.info("Starting RSS watcher")
    conn = None
    try:
        conn = init_db(config.SEEN_ENTRIES_DB)
        while True:
            try:
                poll_once(conn, on_new_entry)
            except RSSFeedError as e:
                logger.error(f"Polling failed, will retry: {e}")
            except DatabaseError as e:
                logger.error(f"Database error, reinitializing connection: {e}")
                try:
                    if conn:
                        conn.close()
                    conn = init_db(config.SEEN_ENTRIES_DB)
                except Exception as e2:
                    logger.error(f"Failed to reinitialize database: {e2}")
                    time.sleep(config.POLL_INTERVAL_SECONDS)
                    continue
            
            logger.debug(f"Sleeping for {config.POLL_INTERVAL_SECONDS} seconds")
            time.sleep(config.POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        logger.info("RSS watcher stopped by user")
    except Exception as e:
        logger.error(f"Fatal error in RSS watcher: {e}")
        raise
    finally:
        if conn:
            conn.close()
            logger.info("Database connection closed")
