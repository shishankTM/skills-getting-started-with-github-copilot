import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@school.edu"],
        },
        "Art Club": {
            "description": "Make art",
            "schedule": "Thursdays",
            "max_participants": 15,
            "participants": [],
        },
    }
    monkeypatch.setattr(app_module, "activities", activities)
    return TestClient(app_module.app)


def test_get_activities_returns_available_activities(client):
    # Arrange: The fixture provides two isolated activities.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()["Chess Club"]["participants"] == ["existing@school.edu"]
    assert response.json()["Art Club"]["participants"] == []


def test_signup_adds_participant(client):
    # Arrange
    email = "new@school.edu"

    # Act
    response = client.post("/activities/Art%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Signed up new@school.edu for Art Club"}
    activities = client.get("/activities").json()
    assert activities["Art Club"]["participants"] == [email]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    activities = client.get("/activities").json()
    assert activities["Chess Club"]["participants"] == [email]


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "new@school.edu"

    # Act
    response = client.post("/activities/Unknown%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    activities = client.get("/activities").json()
    assert activities["Chess Club"]["participants"] == []


def test_unregister_returns_not_found_for_unregistered_participant(client):
    # Arrange
    email = "missing@school.edu"

    # Act
    response = client.delete("/activities/Art%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    activities = client.get("/activities").json()
    assert activities["Art Club"]["participants"] == []


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.delete("/activities/Unknown%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
