from celery import Celery
from app.core.config import settings
import logging

# Suppress Redis connection retry noise
logging.getLogger('celery.backends.redis').setLevel(logging.CRITICAL)
logging.getLogger('kombu.transport.redis').setLevel(logging.CRITICAL)

# Create Celery application
celery_app = Celery(
    'news_app',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        'app.ingestion.scheduler',
        'app.tasks.embedding_tasks',
    ]
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_soft_time_limit=300,  # 5 minutes default
    task_time_limit=600,  # 10 minutes default
    
    # Fail fast when broker is unavailable (don't retry 20 times)
    broker_transport_options={
        'max_retries': 1,
        'interval_start': 0,
        'interval_step': 0,
        'interval_max': 0,
    },
    task_always_eager=False,
    
    # Celery Beat schedule for periodic tasks
    beat_schedule={
        'fetch-all-feeds': {
            'task': 'ingestion.fetch_all_feeds',
            'schedule': 1800.0,  # 30 minutes (in seconds)
        },
        'cleanup-exclusions': {
            'task': 'ingestion.cleanup_old_exclusions',
            'schedule': 86400.0,  # 24 hours (in seconds)
        },
    }
)

# Optional: Configure result expiration
celery_app.conf.result_expires = 3600  # Results expire after 1 hour

if __name__ == '__main__':
    celery_app.start()
