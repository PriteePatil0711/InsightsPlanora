# debug_insights_api.py
from pymongo import MongoClient
from config import MONGO_URI, DB_NAME
from datetime import datetime, timedelta

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

print("=" * 60)
print("DEBUGGING INSIGHTS API")
print("=" * 60)

# Get a sample session to find user_id
sample_session = db.sessions.find_one()
if not sample_session:
    print("\n❌ ERROR: No sessions found in database!")
    print("   Please create a pomodoro session first.")
    exit()

user_id = sample_session.get('user_id')
print(f"\n✓ Testing with User ID: {user_id}")
print(f"  Type: {type(user_id)}")

# Test 1: Check all sessions for this user
print("\n" + "=" * 60)
print("TEST 1: All Sessions for User")
print("=" * 60)

all_sessions = list(db.sessions.find({"user_id": user_id}))
print(f"Total sessions found: {len(all_sessions)}")

if all_sessions:
    print("\nFirst 3 sessions:")
    for i, sess in enumerate(all_sessions[:3], 1):
        print(f"\n  Session {i}:")
        print(f"    - Subject: {sess.get('subject')}")
        print(f"    - Date: {sess.get('date')}")
        print(f"    - Cycles Completed: {sess.get('no_of_cycles_completed')}")
        print(f"    - Timer per Cycle: {sess.get('timer_per_cycle')}")
        print(f"    - Completion Status: {sess.get('completion_status')}")

# Test 2: Hours by Subject (MongoDB Aggregation)
print("\n" + "=" * 60)
print("TEST 2: Hours by Subject (Last 7 Days)")
print("=" * 60)

today = datetime.now()
start_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
print(f"Start Date: {start_date}")
print(f"User ID: {user_id} (type: {type(user_id)})")

pipeline = [
    {
        "$match": {
            "user_id": user_id,
            "date": {"$gte": start_date},
            "completion_status": {"$in": ["Completed", "Incomplete", "Interrupted", "completed", "incomplete", "interrupted"]}
        }
    },
    {
        "$group": {
            "_id": "$subject",
            "total_minutes": {
                "$sum": {
                    "$multiply": [
                        "$no_of_cycles_completed",
                        "$timer_per_cycle"
                    ]
                }
            }
        }
    },
    {
        "$project": {
            "subject": "$_id",
            "total_hours": {"$divide": ["$total_minutes", 60]},
            "_id": 0
        }
    },
    {
        "$sort": {"total_hours": -1}
    }
]

results = list(db.sessions.aggregate(pipeline))
print(f"\n✓ Results: {len(results)} subjects found")

if results:
    print("\nSubjects and Hours:")
    for item in results:
        print(f"  - {item['subject']}: {round(item['total_hours'], 2)} hours")
else:
    print("\n❌ No results from aggregation!")
    print("   Debugging...")
    
    # Check what dates are in the database
    print("\n  Checking dates in database:")
    all_dates = db.sessions.distinct("date", {"user_id": user_id})
    print(f"  Dates found: {all_dates}")
    
    # Check completion statuses
    all_statuses = db.sessions.distinct("completion_status", {"user_id": user_id})
    print(f"  Statuses found: {all_statuses}")

# Test 3: Progress Over Time
print("\n" + "=" * 60)
print("TEST 3: Progress Over Time (Last 30 Days)")
print("=" * 60)

start_date_30 = (today - timedelta(days=30)).strftime("%Y-%m-%d")

pipeline_time = [
    {
        "$match": {
            "user_id": user_id,
            "date": {"$gte": start_date_30},
            "completion_status": {"$in": ["Completed", "Incomplete", "Interrupted", "completed", "incomplete", "interrupted"]}
        }
    },
    {
        "$group": {
            "_id": "$date",
            "total_minutes": {
                "$sum": {
                    "$multiply": [
                        "$no_of_cycles_completed",
                        "$timer_per_cycle"
                    ]
                }
            }
        }
    },
    {
        "$project": {
            "date": "$_id",
            "total_hours": {"$divide": ["$total_minutes", 60]},
            "_id": 0
        }
    },
    {
        "$sort": {"date": 1}
    }
]

time_results = list(db.sessions.aggregate(pipeline_time))
print(f"\n✓ Results: {len(time_results)} days with data")

if time_results:
    print("\nDays and Hours:")
    for item in time_results[:5]:  # Show first 5
        print(f"  - {item['date']}: {round(item['total_hours'], 2)} hours")
else:
    print("\n❌ No time results!")

# Test 4: Stats
print("\n" + "=" * 60)
print("TEST 4: Statistics")
print("=" * 60)

pipeline_total = [
    {
        "$match": {
            "user_id": user_id,
            "completion_status": {"$in": ["Completed", "Incomplete", "Interrupted", "completed", "incomplete", "interrupted"]}
        }
    },
    {
        "$group": {
            "_id": None,
            "total_minutes": {
                "$sum": {
                    "$multiply": [
                        "$no_of_cycles_completed",
                        "$timer_per_cycle"
                    ]
                }
            }
        }
    }
]

total_result = list(db.sessions.aggregate(pipeline_total))
total_hours = round(total_result[0]['total_minutes'] / 60, 1) if total_result else 0
print(f"Total Hours: {total_hours}")

total_sessions_count = db.sessions.count_documents({
    "user_id": user_id,
    "completion_status": {"$in": ["Completed", "Incomplete", "Interrupted", "completed", "incomplete", "interrupted"]}
})
print(f"Total Sessions: {total_sessions_count}")

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)