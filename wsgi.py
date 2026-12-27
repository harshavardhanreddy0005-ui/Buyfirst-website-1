"""WSGI entry point for hosts that want a `wsgi.py` / `application` object (PythonAnywhere, uWSGI, mod_wsgi ...)."""
from store_ledger.app import create_app

application = create_app()
