import sys
from database.db import get_connection
from database.models import create_user, authenticate_user

try:
    print("Testing MongoDB connection...")
    db = get_connection()
    # Pinging database
    db.command('ping')
    print("Connection successful! connected to:", db.name)
    
    print("\nTesting user creation...")
    success, msg = create_user("testuser", "testpass", "testpet")
    print(f"Create user: success={success}, msg={msg}")
    
    print("\nTesting user authentication...")
    auth_success, user_id = authenticate_user("testuser", "testpass")
    print(f"Authenticate user: success={auth_success}, user_id={user_id}")
    
    if auth_success:
        print("\nAll database tests passed successfully!")
    else:
        print("\nFailed during authentication test.")
        
except Exception as e:
    print(f"\nError: {e}")
    sys.exit(1)
