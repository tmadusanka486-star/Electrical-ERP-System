import sys
import os
from urllib.parse import parse_qs, urlencode

# Add the root directory to the sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app


class VercelPathMiddleware:
    """Restore original PATH_INFO forwarded via __vpath rewrite query param on Vercel."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        qs = environ.get('QUERY_STRING', '')
        params = parse_qs(qs, keep_blank_values=True)
        if '__vpath' in params:
            vpath = params.pop('__vpath')[0]
            if not vpath.startswith('/'):
                vpath = '/' + vpath
            environ['PATH_INFO'] = vpath
            environ['QUERY_STRING'] = urlencode(params, doseq=True)
        return self.wsgi_app(environ, start_response)


app.wsgi_app = VercelPathMiddleware(app.wsgi_app)
