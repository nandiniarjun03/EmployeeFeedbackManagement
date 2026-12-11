from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

test_engine = create_engine("sqlite:///./test_employee_feedback.db", connect_args={"check_same_thread": False})
TestSession = sessionmaker(bind=test_engine, autoflush=False)


def get_test_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_test_db
client = TestClient(app)


def reset_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def sample_feedback(department="HR", rating=4):
    return {
        "employee_name": "Priya Nair",
        "department": department,
        "feedback_category": "Training",
        "rating": rating,
        "comments": "The Python training was very useful",
    }


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_create_feedback():
    reset_database()
    response = client.post("/feedback", json=sample_feedback())
    assert response.status_code == 201
    data = response.json()
    assert data["feedback_id"] == 1
    assert data["department"] == "HR"
    assert data["rating"] == 4


def test_get_all_feedback():
    reset_database()
    assert client.get("/feedback").json() == []
    client.post("/feedback", json=sample_feedback())
    client.post("/feedback", json=sample_feedback(department="IT"))
    response = client.get("/feedback")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_feedback_by_id():
    reset_database()
    client.post("/feedback", json=sample_feedback())
    response = client.get("/feedback/1")
    assert response.status_code == 200
    assert response.json()["employee_name"] == "Priya Nair"


def test_get_feedback_invalid_id_returns_404():
    reset_database()
    response = client.get("/feedback/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Feedback with ID 999 not found"


def test_update_rating_and_comments():
    reset_database()
    client.post("/feedback", json=sample_feedback())
    response = client.put("/feedback/1", json={"rating": 2, "comments": "Sessions were too long"})
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 2
    assert data["comments"] == "Sessions were too long"
    assert data["department"] == "HR"


def test_update_only_rating_keeps_comments():
    reset_database()
    client.post("/feedback", json=sample_feedback())
    response = client.put("/feedback/1", json={"rating": 5})
    assert response.status_code == 200
    assert response.json()["rating"] == 5
    assert response.json()["comments"] == "The Python training was very useful"


def test_update_with_invalid_rating_is_rejected():
    reset_database()
    client.post("/feedback", json=sample_feedback())
    assert client.put("/feedback/1", json={"rating": 0}).status_code == 422
    assert client.put("/feedback/1", json={"rating": 6}).status_code == 422
    assert client.get("/feedback/1").json()["rating"] == 4


def test_update_invalid_id_returns_404():
    reset_database()
    response = client.put("/feedback/999", json={"rating": 3})
    assert response.status_code == 404


def test_delete_feedback():
    reset_database()
    client.post("/feedback", json=sample_feedback())
    response = client.delete("/feedback/1")
    assert response.status_code == 200
    assert client.get("/feedback/1").status_code == 404


def test_delete_invalid_id_returns_404():
    reset_database()
    response = client.delete("/feedback/999")
    assert response.status_code == 404


def test_rating_boundaries():
    reset_database()
    assert client.post("/feedback", json=sample_feedback(rating=1)).status_code == 201
    assert client.post("/feedback", json=sample_feedback(rating=5)).status_code == 201
    assert client.post("/feedback", json=sample_feedback(rating=0)).status_code == 422
    assert client.post("/feedback", json=sample_feedback(rating=6)).status_code == 422
    assert client.post("/feedback", json=sample_feedback(rating=-3)).status_code == 422
    assert len(client.get("/feedback").json()) == 2


def test_missing_or_blank_fields_are_rejected():
    reset_database()
    feedback = sample_feedback()
    del feedback["rating"]
    assert client.post("/feedback", json=feedback).status_code == 422
    feedback = sample_feedback()
    feedback["comments"] = "   "
    assert client.post("/feedback", json=feedback).status_code == 422


def test_non_number_id_is_rejected():
    response = client.get("/feedback/abc")
    assert response.status_code == 422


def test_get_feedback_by_department():
    reset_database()
    client.post("/feedback", json=sample_feedback(department="HR"))
    client.post("/feedback", json=sample_feedback(department="IT"))
    client.post("/feedback", json=sample_feedback(department="HR"))
    client.post("/feedback", json=sample_feedback(department="Finance"))
    response = client.get("/feedback/department/HR")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    for feedback in data:
        assert feedback["department"] == "HR"


def test_department_search_ignores_capital_letters():
    reset_database()
    client.post("/feedback", json=sample_feedback(department="Human Resources"))
    response = client.get("/feedback/department/human resources")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_department_with_no_feedback_returns_empty_list():
    reset_database()
    client.post("/feedback", json=sample_feedback(department="HR"))
    response = client.get("/feedback/department/Marketing")
    assert response.status_code == 200
    assert response.json() == []
