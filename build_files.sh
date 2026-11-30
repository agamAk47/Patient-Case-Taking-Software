#!/bin/bash
echo "=== Installing dependencies ==="
python3 -m pip install -r requirements.txt

echo "=== Collecting Static Files ==="
python3 myproject/manage.py collectstatic --noinput --clear

echo "=== Build Complete ==="
