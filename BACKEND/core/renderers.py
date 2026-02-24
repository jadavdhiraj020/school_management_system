from rest_framework.renderers import JSONRenderer


class CustomResponseRenderer(JSONRenderer):
    """
    Standardize all JSON responses from the API to follow:
    {
        "success": true/false,
        "message": "...",
        "data": {} or []
    }
    """

    def render(self, data, accepted_media_type=None, renderer_context=None):
        # Default behavior for browsable API or no context
        if renderer_context is None:
            return super().render(data, accepted_media_type, renderer_context)

        response = renderer_context.get("response")

        # If the response is already handled safely, skip duplicate wrapping
        if getattr(response, "is_custom_rendered", False):
            return super().render(data, accepted_media_type, renderer_context)

        status_code = response.status_code
        is_success = status_code < 400

        # Handle DRF standard exception data structure
        message = "Success"
        formatted_data = data

        if not is_success:
            if isinstance(data, dict):
                # Retrieve custom error message injected by our exception handler
                message = data.pop("message", "An error occurred")
                # Remove extra status_code if it exists from exception handler
                data.pop("status_code", None)
                formatted_data = data
            elif isinstance(data, list):
                message = "Validation Error"
                formatted_data = {"errors": data}
            else:
                message = str(data)
                formatted_data = {}

        response_wrapper = {
            "success": is_success,
            "message": message,
            "data": formatted_data if formatted_data is not None else {},
        }

        # Mark as rendered to prevent double-wrapping in edge cases
        response.is_custom_rendered = True

        return super().render(response_wrapper, accepted_media_type, renderer_context)
