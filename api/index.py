import os
import sys
from pathlib import Path

# Add the Django root folder to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent / "myproject"
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Clear any cached top-level package with the same name if needed
if 'myproject' in sys.modules and not hasattr(sys.modules['myproject'], 'settings'):
    del sys.modules['myproject']

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

from django.core.wsgi import get_wsgi_application

app = get_wsgi_application()
