from celery import Celery
from app.core.config import settings
from app.ingestion.rss_feeds import get_rss_feeds
from app.ingestion.parser import RSSParser
from app.ingestion.storage import ArticleStorage
from app.core.database import SessionLocal
from app.models.excluded_article import ExcludedArticle
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Celery instance
celery = Celery(
    'news_ingestion',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

# Configure Celery
celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
)


@celery.task(name="ingestion.fetch_all_feeds")
def fetch_all_feeds():
    """
    Fetch and process all RSS feeds
    
    Returns:
        Dictionary with summary of articles added
    """
    logger.info("Starting RSS feed ingestion for all feeds")
    
    feeds = get_rss_feeds()
    parser = RSSParser()
    
    total_fetched = 0
    total_saved = 0
    total_duplicates = 0
    feed_results = []
    
    db = SessionLocal()
    try:
        storage = ArticleStorage(db)
        
        for feed_config in feeds:
            try:
                logger.info(f"Processing feed: {feed_config['source_name']}")
                
                # Fetch feed entries
                entries = parser.fetch_feed(feed_config['url'])
                if not entries:
                    logger.warning(f"No entries found for {feed_config['source_name']}")
                    continue
                
                fetched_count = len(entries)
                saved_count = 0
                duplicate_count = 0
                
                # Process each entry
                for entry in entries:
                    article_data = parser.parse_entry(entry, feed_config)
                    if not article_data:
                        continue
                    
                    # Check if paywalled
                    if parser.is_paywalled(article_data['url']):
                        logger.info(f"Skipping paywalled article: {article_data['url']}")
                        continue
                    
                    # Save article
                    article = storage.save_article(article_data)
                    if article:
                        saved_count += 1
                    else:
                        duplicate_count += 1
                
                total_fetched += fetched_count
                total_saved += saved_count
                total_duplicates += duplicate_count
                
                feed_results.append({
                    'source': feed_config['source_name'],
                    'fetched': fetched_count,
                    'saved': saved_count,
                    'duplicates': duplicate_count
                })
                
                logger.info(
                    f"Completed {feed_config['source_name']}: "
                    f"{saved_count} saved, {duplicate_count} duplicates"
                )
            
            except Exception as e:
                logger.error(f"Error processing feed {feed_config['source_name']}: {str(e)}")
                continue
        
        summary = {
            'status': 'completed',
            'timestamp': datetime.utcnow().isoformat(),
            'total_fetched': total_fetched,
            'total_saved': total_saved,
            'total_duplicates': total_duplicates,
            'feeds_processed': len(feed_results),
            'feed_results': feed_results
        }
        
        logger.info(f"Ingestion completed: {total_saved} articles saved")
        return summary
    
    except Exception as e:
        logger.error(f"Fatal error in fetch_all_feeds: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }
    finally:
        db.close()


@celery.task(name="ingestion.fetch_single_feed")
def fetch_single_feed(feed_config: dict):
    """
    Fetch and process a single RSS feed
    
    Args:
        feed_config: Feed configuration dictionary
        
    Returns:
        Count of articles saved
    """
    logger.info(f"Processing single feed: {feed_config.get('source_name')}")
    
    parser = RSSParser()
    db = SessionLocal()
    
    try:
        storage = ArticleStorage(db)
        
        # Fetch feed entries
        entries = parser.fetch_feed(feed_config['url'])
        if not entries:
            logger.warning(f"No entries found for {feed_config['source_name']}")
            return 0
        
        saved_count = 0
        
        # Process each entry
        for entry in entries:
            article_data = parser.parse_entry(entry, feed_config)
            if not article_data:
                continue
            
            # Check if paywalled
            if parser.is_paywalled(article_data['url']):
                continue
            
            # Save article
            article = storage.save_article(article_data)
            if article:
                saved_count += 1
        
        logger.info(f"Saved {saved_count} articles from {feed_config['source_name']}")
        return saved_count
    
    except Exception as e:
        logger.error(f"Error processing feed: {str(e)}")
        return 0
    finally:
        db.close()


@celery.task(name="ingestion.cleanup_old_exclusions")
def cleanup_old_exclusions():
    """
    Delete expired excluded articles
    
    Returns:
        Count of deleted exclusions
    """
    logger.info("Starting cleanup of old exclusions")
    
    db = SessionLocal()
    try:
        # Delete expired exclusions
        deleted_count = db.query(ExcludedArticle).filter(
            ExcludedArticle.expires_at < datetime.utcnow()
        ).delete()
        
        db.commit()
        
        logger.info(f"Deleted {deleted_count} expired exclusions")
        return deleted_count
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error cleaning up exclusions: {str(e)}")
        return 0
    finally:
        db.close()
