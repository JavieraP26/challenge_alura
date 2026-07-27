"""
Entry point for Vercel serverless functions.
This file is imported by Vercel's Python runtime.
"""

from src.api import app

# Vercel expects a WSGI app
# FastAPI apps are ASGI, so we export the app directly
# Vercel will handle the ASGI conversion

handler = app
