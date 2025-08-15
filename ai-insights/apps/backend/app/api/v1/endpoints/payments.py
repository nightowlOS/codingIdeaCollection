from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import stripe

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.user import User as UserModel
from app.core.config import settings
from app.crud import crud_user

router = APIRouter()
stripe.api_key = settings.STRIPE_API_KEY

@router.post("/create-checkout-session")
async def create_checkout_session(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    """
    Creates a Stripe Checkout session for the user to upgrade to the Pro plan.
    """
    stripe_customer_id = current_user.stripe_customer_id
    if not stripe_customer_id:
        # Create a new Stripe customer
        customer = stripe.Customer.create(
            email=current_user.email,
            metadata={"user_id": current_user.id},
        )
        stripe_customer_id = customer.id
        # Update our user record with the new Stripe customer ID
        current_user.stripe_customer_id = stripe_customer_id
        db.add(current_user)
        db.commit()
        db.refresh(current_user)

    try:
        checkout_session = stripe.checkout.Session.create(
            customer=stripe_customer_id,
            payment_method_types=["card"],
            line_items=[
                {
                    "price": settings.STRIPE_PRO_PRICE_ID,
                    "quantity": 1,
                },
            ],
            mode="subscription",
            success_url=f"{settings.FRONTEND_URL}/dashboard?payment=success",
            cancel_url=f"{settings.FRONTEND_URL}/dashboard?payment=canceled",
        )
        return {"url": checkout_session.url}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create Stripe session: {e}",
        )
