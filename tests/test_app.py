"""Backend tests for the Mergington High School activities API."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi.testclient import TestClient

from app import activities, app

client = TestClient(app)

TEST_EMAIL = "test-student@mergington.edu"


def test_get_activities_returns_all_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 6
    for name in ("Chess Club", "Programming Class", "Gym Class", "Art Club", "Robotics Club", "Debate Club"):
        assert name in data
        assert data[name]["description"]


def test_signup_adds_student_and_duplicate_is_rejected():
    activity = "Art Club"
    if TEST_EMAIL in activities[activity]["participants"]:
        activities[activity]["participants"].remove(TEST_EMAIL)
    response = client.post(f"/activities/{activity}/signup", params={"email": TEST_EMAIL})
    assert response.status_code == 200
    assert TEST_EMAIL in activities[activity]["participants"]
    duplicate = client.post(f"/activities/{activity}/signup", params={"email": TEST_EMAIL})
    assert duplicate.status_code == 400


def test_signup_unknown_activity_returns_404():
    response = client.post("/activities/Unknown%20Club/signup", params={"email": TEST_EMAIL})
    assert response.status_code == 404


def test_unregister_removes_student():
    activity = "Debate Club"
    if TEST_EMAIL not in activities[activity]["participants"]:
        activities[activity]["participants"].append(TEST_EMAIL)
    response = client.request("DELETE", f"/activities/{activity}/unregister", params={"email": TEST_EMAIL})
    assert response.status_code == 200
    assert TEST_EMAIL not in activities[activity]["participants"]


def test_unregister_not_signed_up_returns_404():
    response = client.request("DELETE", "/activities/Debate%20Club/unregister", params={"email": "nobody@mergington.edu"})
    assert response.status_code == 404
