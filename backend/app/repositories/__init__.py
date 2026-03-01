# Expose the factory and base interface
from .base import GameStateRepository
from .factory import get_repository

__all__ = ["GameStateRepository", "get_repository"]
