from celery import Celery

from app.core.config import settings

celery_app = Celery("keyestate", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"app.workers.tasks.generate_access_code_task": {"queue": "lock-codes"}}
