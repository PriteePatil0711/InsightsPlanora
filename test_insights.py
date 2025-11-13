"""
Test script to verify your insights data
Run this from your PLANORA folder: python test_insights.py
"""

from planora_app.extensions import get_db

db = get_db()

print("=" * 60)
print("🔍 TESTING INSIGHTS DATA")
print("=" * 60)

# Get first user
user = db.users.find_one()
if not user:
    print("❌ No users found!")
    exit()

user_id = str(user['_id'])
username = user.get('username', 'Unknown')

print(f"\n✅ Testing for user: {username}")
print(f"📝 User ID: {user_id}")

# Check sessions
sessions = list(db.sessions.find({"user_id": user_id}))
print(f"\n📊 Total sessions found: {len(sessions)}")

if len(sessions) == 0:
    print("❌ No sessions found! You need to create study sessions first.")
    exit()

# Show session breakdown
print("\n" + "=" * 60)
print("SESSION BREAKDOWN:")
print("=" * 60)

from collections import defaultdict

# By subject
subjects = defaultdict(int)
# By status
statuses = defaultdict(int)
# By date
dates = defaultdict(int)

total_minutes = 0

for session in sessions:
    subject = session.get('subject', 'Unknown')
    status = session.get('completion_status', 'Unknown')
    date = session.get('date', 'Unknown')
    
    cycles_completed = session.get('no_of_cycles_completed', 0)
    timer_per_cycle = session.get('timer_per_cycle', 0)
    minutes = cycles_completed * timer_per_cycle
    
    subjects[subject] += minutes
    statuses[status] += 1
    dates[date] += minutes
    total_minutes += minutes

print(f"\n📚 BY SUBJECT:")
for subject, minutes in subjects.items():
    hours = minutes / 60
    print(f"   {subject}: {hours:.2f} hours ({minutes} mins)")

print(f"\n📊 BY STATUS:")
for status, count in statuses.items():
    print(f"   {status}: {count} sessions")

print(f"\n📅 BY DATE (showing first 5):")
sorted_dates = sorted(dates.items(), reverse=True)[:5]
for date, minutes in sorted_dates:
    hours = minutes / 60
    print(f"   {date}: {hours:.2f} hours")

print(f"\n⏱️  TOTAL STUDY TIME: {total_minutes / 60:.2f} hours")

# Check date range
all_dates = [s.get('date') for s in sessions if s.get('date')]
if all_dates:
    oldest = min(all_dates)
    newest = max(all_dates)
    print(f"\n📆 DATE RANGE: {oldest} to {newest}")

# Test MongoDB aggregation (same as used in insights)
print("\n" + "=" * 60)
print("TESTING AGGREGATION (same as insights API):")
print("=" * 60)

pipeline = [
    {
        "$match": {
            "user_id": user_id,
            "completion_status": {"$in": ["Completed", "Incomplete", "Interrupted"]}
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

if results:
    print("\n✅ Aggregation successful! Results:")
    for item in results:
        print(f"   {item['subject']}: {item['total_hours']:.2f} hours")
else:
    print("\n⚠️  Aggregation returned no results")
    print("   This might mean your completion_status values don't match")
    print("   Your statuses:", list(statuses.keys()))

print("\n" + "=" * 60)
print("✅ TEST COMPLETE!")
print("=" * 60)
print("\nNow try accessing:")
print(f"   http://127.0.0.1:5000/insights/")
print(f"   http://127.0.0.1:5000/insights/api/stats")
print(f"   http://127.0.0.1:5000/insights/api/hours-by-subject?filter_type=all")