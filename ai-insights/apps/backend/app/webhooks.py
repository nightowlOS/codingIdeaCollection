import stripe
from fastapi import APIRouter, Request, Header, HTTPException, Depends, status
from sqlalchemy.orm import Session
import logging

from app.core.config import settings
from app.core.database import get_db
from app.crud import crud_user
from app.models.user import Plan

router = APIRouter()
stripe.api_key = settings.STRIPE_API_KEY
log = logging.getLogger(__name__)

@router.post("/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Stripe webhook handler to process subscription events.
    """
    if stripe_signature is None:
        raise HTTPException(status_code=400, detail="Missing Stripe-Signature header")

    try:
        payload = await request.body()
        event = stripe.Webhook.construct_event(
            payload=payload, sig_header=stripe_signature, secret=settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        raise HTTPException(status_code=400, detail=f"Invalid payload: {e}")
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        raise HTTPException(status_code=400, detail=f"Invalid signature: {e}")

    # Handle the event
    if event['type'] in ['customer.subscription.created', 'customer.subscription.updated']:
        subscription = event['data']['object']
        customer_id = subscription['customer']
        price_id = subscription['items']['data'][0]['price']['id']

        new_plan = Plan.FREE # Default to free
        if price_id == settings.STRIPE_PRO_PRICE_ID:
            new_plan = Plan.PRO

        log.info(f"Updating plan for customer {customer_id} to {new_plan.value}")
        crud_user.user.update_plan(db, stripe_customer_id=customer_id, plan=new_plan)

    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        customer_id = subscription['customer']

        # Revert user to the free plan
        log.info(f"Reverting plan for customer {customer_id} to free")
        crud_user.user.update_plan(db, stripe_customer_id=customer_id, plan=Plan.FREE)

    else:
        log.info(f"Unhandled Stripe event type: {event['type']}")

    return {"status": "success"}
