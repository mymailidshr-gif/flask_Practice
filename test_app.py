
import pytest
from urllib.parse import urlsplit

from bson.objectid import ObjectId
from pymongo.errors import PyMongoError

from app import app, mongo


@pytest.fixture
def client():
    """Create a test client and prepare an isolated test database."""

    app.config["TESTING"] = True

    # Safety check: tests must use only the dedicated test database
    mongo_uri = app.config.get("MONGO_URI", "")
    database_name = urlsplit(mongo_uri).path.strip("/")

    if database_name != "test_student_db":
        pytest.fail(
            "Unsafe MongoDB URI! Tests must use test_student_db only."
        )

    test_client = app.test_client()

    # Setup: clear existing test data and insert sample student
    with app.app_context():
        mongo.db.students.delete_many({})

        mongo.db.students.insert_one({
            "_id": ObjectId("66fddff25f4b5f6a0a123456"),
            "name": "Test Student",
            "email": "test@student.com",
            "course": "Flask",
        })

    yield test_client

    # Teardown: remove only the dedicated test database
    with app.app_context():
        mongo.cx.drop_database("test_student_db")


def test_home_page(client):
    """Test whether the home page loads and displays students."""

    response = client.get("/")

    assert response.status_code == 200
    assert b"Test Student" in response.data
    assert b"test@student.com" in response.data


def test_add_student(client):
    """Test adding a new student."""

    data = {
        "name": "New User",
        "email": "new@user.com",
        "course": "Python",
    }

    response = client.post(
        "/add",
        data=data,
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"New User" in response.data
    assert b"new@user.com" in response.data


def test_update_student(client):
    """Test updating an existing student."""

    student_id = "66fddff25f4b5f6a0a123456"

    data = {
        "name": "Updated Name",
        "email": "updated@student.com",
        "course": "Updated Course",
    }

    response = client.post(
        f"/update/{student_id}",
        data=data,
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Updated Name" in response.data
    assert b"updated@student.com" in response.data


def test_delete_student(client):
    """Test deleting a student."""

    with app.app_context():
        student_id = mongo.db.students.insert_one({
            "name": "Temp User",
            "email": "temp@user.com",
            "course": "Temp Course",
        }).inserted_id

    response = client.get(
        f"/delete/{student_id}",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Temp User" not in response.data

    # Verify that the student was actually deleted
    with app.app_context():
        deleted_student = mongo.db.students.find_one({
            "_id": student_id
        })

        assert deleted_student is None


def test_health_ok(client):
    """Test health check when MongoDB is reachable."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "database": "connected",
    }


def test_health_database_down(client, monkeypatch):
    """Test health check when MongoDB is unreachable."""

    def fail(*args, **kwargs):
        raise PyMongoError("database down")

    monkeypatch.setattr(
        type(mongo.cx.admin),
        "command",
        fail,
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.get_json() == {
        "status": "error",
        "database": "unreachable",
    }


def test_unknown_route(client):
    """Test that an unknown page returns HTTP 404."""

    response = client.get("/no-such-page")

    assert response.status_code == 404
