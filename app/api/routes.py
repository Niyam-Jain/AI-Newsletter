"""API routes for newsletter subscriptions."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging
from app.core.database import get_db
from app.core.utils import generate_unsubscribe_token
from app.models import User, Topic, Subscription
from app.schemas import UserCreate, UserResponse, TopicResponse, SubscriptionCreate, SubscriptionResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/topics", response_model=List[TopicResponse])
def list_topics(db: Session = Depends(get_db)):
    """
    Get list of all available newsletter topics.

    Returns:
        List of active topics
    """
    topics = db.query(Topic).filter(Topic.is_active == True).all()
    return topics


@router.post("/subscribe", response_model=dict)
def subscribe(subscription_data: SubscriptionCreate, db: Session = Depends(get_db)):
    """
    Subscribe to one or more newsletter topics.

    Creates a user if email doesn't exist, then creates subscriptions for selected topics.

    Args:
        subscription_data: Subscription request with email, topic_slugs, and frequency

    Returns:
        Success message with subscription details
    """
    try:
        # Check if user exists, create if not
        user = db.query(User).filter(User.email == subscription_data.email).first()

        if not user:
            # Create new user
            user = User(
                name=subscription_data.name,
                email=subscription_data.email,
                unsubscribe_token=generate_unsubscribe_token(),
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info(f"Created new user: {user.email}")
        else:
            # Update user's name if provided
            if subscription_data.name:
                user.name = subscription_data.name
                db.commit()

        # Get topics by slugs
        topics = db.query(Topic).filter(Topic.slug.in_(subscription_data.topic_slugs), Topic.is_active == True).all()

        if not topics:
            raise HTTPException(status_code=404, detail="No valid topics found")

        # Create or update subscriptions
        created_subscriptions = []
        updated_subscriptions = []

        for topic in topics:
            # Check if subscription already exists
            existing_subscription = (
                db.query(Subscription)
                .filter(Subscription.user_id == user.id, Subscription.topic_id == topic.id)
                .first()
            )

            if existing_subscription:
                # Update existing subscription
                existing_subscription.frequency = subscription_data.frequency
                existing_subscription.is_active = True
                updated_subscriptions.append(topic.name)
                logger.info(f"Updated subscription for {user.email} to {topic.name}")
            else:
                # Create new subscription
                subscription = Subscription(
                    user_id=user.id,
                    topic_id=topic.id,
                    frequency=subscription_data.frequency,
                    is_active=True,
                )
                db.add(subscription)
                created_subscriptions.append(topic.name)
                logger.info(f"Created subscription for {user.email} to {topic.name}")

        db.commit()

        return {
            "success": True,
            "message": "Subscriptions updated successfully",
            "email": user.email,
            "frequency": subscription_data.frequency,
            "subscribed_topics": created_subscriptions,
            "updated_topics": updated_subscriptions,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating subscription: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create subscription")


@router.get("/unsubscribe")
def unsubscribe(token: str = Query(...), topic: str = Query(...), db: Session = Depends(get_db)):
    """
    Unsubscribe from a specific topic using unsubscribe token.

    Args:
        token: User's unsubscribe token
        topic: Topic slug to unsubscribe from

    Returns:
        Success message or HTML page
    """
    try:
        # Find user by token
        user = db.query(User).filter(User.unsubscribe_token == token).first()

        if not user:
            raise HTTPException(status_code=404, detail="Invalid unsubscribe token")

        # Find topic
        topic_obj = db.query(Topic).filter(Topic.slug == topic).first()

        if not topic_obj:
            raise HTTPException(status_code=404, detail="Topic not found")

        # Find subscription
        subscription = (
            db.query(Subscription)
            .filter(Subscription.user_id == user.id, Subscription.topic_id == topic_obj.id)
            .first()
        )

        if not subscription:
            raise HTTPException(status_code=404, detail="Subscription not found")

        # Deactivate subscription
        subscription.is_active = False
        db.commit()

        logger.info(f"Unsubscribed {user.email} from {topic_obj.name}")

        # Return HTML page (in production, this would be a nice unsubscribe confirmation page)
        return {
            "success": True,
            "message": f"You have been unsubscribed from {topic_obj.name} newsletter",
            "email": user.email,
            "topic": topic_obj.name,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing unsubscribe: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to process unsubscribe request")


@router.post("/unsubscribe-all")
def unsubscribe_all(token: str = Query(...), db: Session = Depends(get_db)):
    """
    Unsubscribe from all topics using unsubscribe token.

    Args:
        token: User's unsubscribe token

    Returns:
        Success message
    """
    try:
        # Find user by token
        user = db.query(User).filter(User.unsubscribe_token == token).first()

        if not user:
            raise HTTPException(status_code=404, detail="Invalid unsubscribe token")

        # Deactivate all subscriptions
        db.query(Subscription).filter(Subscription.user_id == user.id).update({"is_active": False})
        db.commit()

        logger.info(f"Unsubscribed {user.email} from all topics")

        return {
            "success": True,
            "message": "You have been unsubscribed from all newsletters",
            "email": user.email,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing unsubscribe-all: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to process unsubscribe request")


@router.get("/subscriptions/{email}", response_model=List[dict])
def get_user_subscriptions(email: str, db: Session = Depends(get_db)):
    """
    Get all subscriptions for a user by email.

    Args:
        email: User's email address

    Returns:
        List of active subscriptions
    """
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    subscriptions = (
        db.query(Subscription)
        .join(Topic)
        .filter(Subscription.user_id == user.id, Subscription.is_active == True)
        .all()
    )

    result = []
    for sub in subscriptions:
        result.append({
            "topic_name": sub.topic.name,
            "topic_slug": sub.topic.slug,
            "frequency": sub.frequency,
            "subscribed_at": sub.created_at,
        })

    return result


@router.get("/health")
def health_check():
    """
    Health check endpoint.

    Returns:
        Status information
    """
    return {
        "status": "healthy",
        "service": "AI Newsletter Platform",
        "version": "1.0.0",
    }
