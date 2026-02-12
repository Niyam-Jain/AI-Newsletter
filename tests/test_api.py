"""Sample tests for the API endpoints."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db
from app.models.base import Base
from app.models import User, Topic, Subscription
from app.core.utils import generate_unsubscribe_token
import json

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def test_db():
    """Create test database and tables."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Create test client."""
    return TestClient(app)


@pytest.fixture(scope="function")
def sample_topic(test_db):
    """Create a sample topic."""
    db = TestingSessionLocal()
    topic = Topic(
        name="Test Topic",
        slug="test-topic",
        description="Test topic description",
        rss_feeds=json.dumps(["https://example.com/rss"]),
        news_api_query="test query",
        is_active=True,
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    db.close()
    return topic


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check returns 200."""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestTopicsEndpoint:
    """Tests for topics endpoint."""

    def test_list_topics_empty(self, client):
        """Test listing topics when none exist."""
        response = client.get("/api/topics")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_topics_with_data(self, client, sample_topic):
        """Test listing topics with data."""
        response = client.get("/api/topics")
        assert response.status_code == 200
        topics = response.json()
        assert len(topics) == 1
        assert topics[0]["slug"] == "test-topic"
        assert topics[0]["name"] == "Test Topic"


class TestSubscribeEndpoint:
    """Tests for subscribe endpoint."""

    def test_subscribe_new_user(self, client, sample_topic):
        """Test subscribing a new user."""
        response = client.post(
            "/api/subscribe",
            json={
                "email": "newuser@example.com",
                "topic_slugs": ["test-topic"],
                "frequency": "daily",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["email"] == "newuser@example.com"
        assert "test-topic" in str(data["subscribed_topics"])

    def test_subscribe_existing_user(self, client, sample_topic):
        """Test subscribing an existing user to new topic."""
        # First subscription
        client.post(
            "/api/subscribe",
            json={
                "email": "user@example.com",
                "topic_slugs": ["test-topic"],
                "frequency": "daily",
            },
        )

        # Second subscription (should update)
        response = client.post(
            "/api/subscribe",
            json={
                "email": "user@example.com",
                "topic_slugs": ["test-topic"],
                "frequency": "weekly",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["frequency"] == "weekly"

    def test_subscribe_invalid_topic(self, client):
        """Test subscribing to non-existent topic."""
        response = client.post(
            "/api/subscribe",
            json={
                "email": "user@example.com",
                "topic_slugs": ["invalid-topic"],
                "frequency": "daily",
            },
        )
        assert response.status_code == 404

    def test_subscribe_invalid_frequency(self, client, sample_topic):
        """Test subscribing with invalid frequency."""
        response = client.post(
            "/api/subscribe",
            json={
                "email": "user@example.com",
                "topic_slugs": ["test-topic"],
                "frequency": "invalid",
            },
        )
        assert response.status_code == 422  # Validation error


class TestUnsubscribeEndpoint:
    """Tests for unsubscribe endpoint."""

    def test_unsubscribe_valid(self, client, sample_topic):
        """Test valid unsubscribe request."""
        # Create subscription
        db = TestingSessionLocal()
        user = User(
            email="user@example.com",
            unsubscribe_token=generate_unsubscribe_token(),
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        subscription = Subscription(
            user_id=user.id,
            topic_id=sample_topic.id,
            frequency="daily",
            is_active=True,
        )
        db.add(subscription)
        db.commit()
        db.close()

        # Unsubscribe
        response = client.get(
            f"/api/unsubscribe?token={user.unsubscribe_token}&topic={sample_topic.slug}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_unsubscribe_invalid_token(self, client, sample_topic):
        """Test unsubscribe with invalid token."""
        response = client.get(
            f"/api/unsubscribe?token=invalid-token&topic={sample_topic.slug}"
        )
        assert response.status_code == 404


class TestGetSubscriptionsEndpoint:
    """Tests for get subscriptions endpoint."""

    def test_get_subscriptions_non_existent_user(self, client):
        """Test getting subscriptions for non-existent user."""
        response = client.get("/api/subscriptions/nonexistent@example.com")
        assert response.status_code == 404

    def test_get_subscriptions_existing_user(self, client, sample_topic):
        """Test getting subscriptions for existing user."""
        # Create subscription
        db = TestingSessionLocal()
        user = User(
            email="user@example.com",
            unsubscribe_token=generate_unsubscribe_token(),
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        subscription = Subscription(
            user_id=user.id,
            topic_id=sample_topic.id,
            frequency="daily",
            is_active=True,
        )
        db.add(subscription)
        db.commit()
        db.close()

        # Get subscriptions
        response = client.get("/api/subscriptions/user@example.com")
        assert response.status_code == 200
        subs = response.json()
        assert len(subs) == 1
        assert subs[0]["topic_slug"] == "test-topic"
        assert subs[0]["frequency"] == "daily"


# Run tests with: pytest tests/test_api.py -v
