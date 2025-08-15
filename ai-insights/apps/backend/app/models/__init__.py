# This file makes the 'models' directory a Python package.
# It also serves as a convenient place to import all models,
# so that they are registered with SQLAlchemy's declarative base.

from app.core.database import Base
from .user import User
from .document import Document
from .analysis import Analysis
from .usage import Usage

__all__ = ["Base", "User", "Document", "Analysis", "Usage"]
