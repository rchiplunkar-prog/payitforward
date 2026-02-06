import pandas as pd
import os

def create_mock_data(directory="data"):
    if not os.path.exists(directory):
        os.makedirs(directory)

    # 1. Contacts
    contacts = pd.DataFrame([
        [101, "Amit", "Sharma", "amit@example.com", "Active", True, "Livingston", "NJ", "07039"],
        [102, "Sarah", "Jones", "sjones@test.com", "Lapsed", False, "New York", "NY", "10001"],
        [103, "Raj", "Patel", "raj.p@demo.com", "Active", True, "Edison", "NJ", "08817"]
    ], columns=["contact_id", "first_name", "last_name", "email", "member_status", "is_member", "city", "state", "zip"])

    # 2. Events
    events = pd.DataFrame([
        [501, "Samvaad 2024", "Samvaad", "2024-05-20", "Livingston", "NJ", 20, 40, 0, 10],
        [502, "Sujaag Seminar", "Sujaag", "2024-06-15", "Edison", "NJ", 15, 30, 0, 5]
    ], columns=["event_id", "event_name", "event_type", "event_date", "event_city", "event_state", 
                "member_ticket_price", "nonmember_ticket_price", "volunteer_ticket_price", "ec_ticket_price"])

    # 3. Registration
    reg = pd.DataFrame([
        [101, 501, "Member", 2],
        [103, 501, "EC", 1],
        [102, 502, "NonMember", 1]
    ], columns=["contact_id", "event_id", "event_ticket_type", "num_tickets"])

    contacts.to_csv(f"{directory}/contacts.csv", index=False)
    events.to_csv(f"{directory}/events.csv", index=False)
    reg.to_csv(f"{directory}/registrations.csv", index=False)
    print("Mock data generated successfully in /data folder.")

if __name__ == "__main__":
    create_mock_data()
