from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """
    Custom exception handler for Django REST Framework that adds
    the `status_code` to the response and logs server errors.
    """
    # Call REST framework's default exception handler first,
    # to get the standard error response.
    response = exception_handler(exc, context)

    # Now add the HTTP status code to the response.
    if response is not None:
        response.data['status_code'] = response.status_code

        # Format the error message consistently
        if 'detail' in response.data:
            response.data['message'] = response.data['detail']
            del response.data['detail']
        else:
            response.data['message'] = "Validation Error"

    else:
        # If response is None, it means it's a 500 error not caught by DRF
        logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
        return Response(
            {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": "An internal server error occurred."
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response
