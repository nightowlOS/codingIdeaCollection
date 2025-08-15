from sqlalchemy.orm import Session
from typing import Optional

from app.models.user import User
from app.schemas.user import UserCreate # I need to create this schema

class CRUDUser:
    def get(self, db: Session, *, id: str) -> Optional[User]:
        return db.query(User).filter(User.id == id).first()

    def get_by_email(self, db: Session, *, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def create(self, db: Session, *, obj_in: UserCreate) -> User:
        db_obj = User(
            id=obj_in.id,
            email=obj_in.email,
            # Plan defaults to 'free' in the model
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_or_create(self, db: Session, *, user_id: str, email: str) -> User:
        """
        Gets a user by ID, or creates them if they don't exist.
        This is used to sync users from Clerk JWTs into our database.
        """
        user = self.get(db, id=user_id)
        if not user:
            user_in = UserCreate(id=user_id, email=email)
            user = self.create(db, obj_in=user_in)
        return user

    def update_plan(self, db: Session, *, stripe_customer_id: str, plan: str) -> Optional[User]:
        """
        Updates a user's plan based on their Stripe customer ID.
        """
        user = db.query(User).filter(User.stripe_customer_id == stripe_customer_id).first()
        if user:
            user.plan = plan
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

user = CRUDUser()
