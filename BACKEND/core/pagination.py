from rest_framework.pagination import PageNumberPagination


class StandardResultsPagination(PageNumberPagination):
    """Standard pagination for all API endpoints."""
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class SmallResultsPagination(PageNumberPagination):
    """Smaller pagination for lightweight endpoints."""
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50
