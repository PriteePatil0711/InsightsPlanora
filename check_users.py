from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

print("\n" + "="*60)
print("CHECKING USERS IN DATABASE")
print("="*60 + "\n")

# Get all users
users = list(db.users.find({}))

if not users:
    print("❌ NO USERS FOUND in the database!")
    print("\nYou need to:")
    print("1. Go to http://127.0.0.1:5000/auth/signup")
    print("2. Create a new account")
    print("3. Then login with those credentials\n")
else:
    print(f"✅ Found {len(users)} user(s):\n")
    
    for i, user in enumerate(users, 1):
        print(f"User {i}:")
        print(f"  - ID: {user.get('_id')}")
        print(f"  - Email: {user.get('email', 'N/A')}")
        print(f"  - Username: {user.get('username', 'N/A')}")
        print(f"  - Name: {user.get('name', 'N/A')}")
        
        # Note: We can't show password as it should be hashed
        if 'password' in user:
            print(f"  - Password: [HASHED - cannot display]")
        
        print()

print("="*60)
print("\n💡 TIP: If you don't remember the password, you can:")
print("1. Create a new test account via signup")
print("2. Or create a test user using the script below\n")
print("="*60 + "\n")