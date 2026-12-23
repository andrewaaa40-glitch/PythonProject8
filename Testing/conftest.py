# Test environment configuration

import os
import pytest

# Sets a temp SQLite database before importing app.py
os.environ["TEST_DATABASE_URI"] = "sqlite://"

os.environ["SECRET_KEY"] = "TestEnvironmentKey123"

from app import app, db


@pytest.fixture
def client():
    # Enable Flask testing mode
    app.config["TESTING"] = True

    with app.app_context():

        # Verify the test database is being used so no changes effect the main database
        assert str(db.engine.url) == "sqlite://"

        # Create the database tables required for testing
        db.create_all()

        # Imitates a client submitting requests
        yield app.test_client()

        # Remove test data and tables after execution
        db.session.remove()
        db.drop_all()