from django.utils.deprecation import MiddlewareMixin
from Record.models import Page

class SyncPagesMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Sync Page table on every request
        Page.sync_pages()
        return None