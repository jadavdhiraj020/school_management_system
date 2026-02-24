import logging
import time

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    """
    Middleware to log standard request/response information.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()

        response = self.get_response(request)

        duration = time.time() - start_time
        response_ms = duration * 1000

        # Log request and response details
        if request.path.startswith("/api/"):
            log_data = {
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "user": (
                    request.user.username
                    if request.user.is_authenticated
                    else "anonymous"
                ),
                "duration_ms": round(response_ms, 2),
            }

            if response.status_code >= 500:
                logger.error(f"API Error 500: {log_data}")
            elif response.status_code >= 400:
                logger.warning(f"API Warning {response.status_code}: {log_data}")
            else:
                logger.info(f"API Request: {log_data}")

        return response
