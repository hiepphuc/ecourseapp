from rest_framework.pagination import PageNumberPagination

class CoursePaginator(PageNumberPagination):
    page_size = 8
    page_query_param = 'page'

class CommentPaginator(PageNumberPagination):
    page_size = 20