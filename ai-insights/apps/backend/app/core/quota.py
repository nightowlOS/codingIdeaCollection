from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.user import User, Plan
from app.crud import crud_usage
from app.core.config import settings

# In a real app, pro plan limits would also be in settings
PRO_PLAN_DOC_LIMIT = 500

class QuotaEnforcer:
    def __init__(self, cost: int = 1):
        self.cost = cost # Cost in documents, can be extended for minutes

    async def __call__(self, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
        """
        A FastAPI dependency that enforces usage quotas.
        """
        current_period = datetime.utcnow().date().replace(day=1)
        usage = crud_usage.usage.get_or_create(db, user_id=user.id, period=current_period)

        limit = settings.DEFAULT_FREE_LIMIT_DOCS
        if user.plan == Plan.PRO:
            limit = PRO_PLAN_DOC_LIMIT

        if usage.docs_used + self.cost > limit:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Quota exceeded. Used {usage.docs_used}/{limit} documents. Please upgrade your plan."
            )

        # If we were to charge for minutes, we would check that here too.
        # This dependency only checks the quota, it doesn't increment it.
        # The increment should happen after the task is successfully processed.

# Create an instance of the dependency for document-based checks
requires_doc_quota = QuotaEnforcer(cost=1)
