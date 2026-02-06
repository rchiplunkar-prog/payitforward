from fastapi.testclient import TestClient
from rest_server import app

client = TestClient(app)

def test_lapsed_contacts_query():
    # Query: Filter lapsed members
    query_code = "df_contacts[df_contacts['member_status'] == 'Lapsed']"
    response = client.post("/execute", json={"code": query_code})
    assert response.status_code == 200
    data = response.json()
    assert data["row_count"] == 1
    assert data["rows"][0][1] == "Sarah"

def test_join_query():
    # Query: Join Contacts and Registration to see names of people who registered
    query_code = "pd.merge(df_contacts, df_reg, on='contact_id')[['first_name', 'event_id']]"
    response = client.post("/execute", json={"code": query_code})
    assert response.status_code == 200
    assert "first_name" in [c['name'] for c in response.json()['columns']]
