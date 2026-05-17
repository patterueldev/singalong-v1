"""
Routes package - contains all endpoint handlers.
Each route is separated into its own module following Single Responsibility Principle.
"""

from .identify import identify_bp
from .download import download_bp
from .search import search_bp
from .enhance import enhance_bp

__all__ = [
    'identify_bp',
    'download_bp',
    'search_bp',
    'enhance_bp',
]
