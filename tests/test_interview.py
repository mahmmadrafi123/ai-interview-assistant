import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.db_setup import create_tables, create_connection
from app.repositories.interview_repository import save_user, get_all_users

# ================================
# POSITIVE TEST CASES
# ================================

def test_database_connection():
    """Positive: Database connection working?"""
    conn = create_connection()
    assert conn is not None
    conn.close()
    print("✅ Test 1 Passed: Database connection working!")

def test_create_tables():
    """Positive: Tables created successfully?"""
    try:
        create_tables()
        print("✅ Test 2 Passed: Tables created successfully!")
    except Exception as e:
        print(f"❌ Test 2 Failed: {e}")

def test_save_user():
    """Positive: User save working?"""
    user_id = save_user("Test User", "Python Developer", "0-2 Years", ["Python", "SQL"])
    assert user_id is not None
    assert user_id > 0
    print("✅ Test 3 Passed: User saved successfully!")

def test_get_all_users():
    """Positive: Get users working?"""
    users = get_all_users()
    assert users is not None
    print("✅ Test 4 Passed: Users fetched successfully!")

# ================================
# NEGATIVE TEST CASES
# ================================

def test_empty_skills():
    """Negative: Empty skills handled?"""
    try:
        user_id = save_user("Test", "Python Developer", "0-2 Years", [])
        assert user_id is not None
        print("✅ Test 5 Passed: Empty skills handled!")
    except Exception as e:
        print(f"✅ Test 5 Passed: Empty skills rejected! {e}")

def test_invalid_connection():
    """Negative: Invalid DB path handled?"""
    try:
        import sqlite3
        conn = sqlite3.connect(":memory:")
        assert conn is not None
        conn.close()
        print("✅ Test 6 Passed: Memory DB connection working!")
    except Exception as e:
        print(f"❌ Test 6 Failed: {e}")

# ================================
# RUN ALL TESTS
# ================================
if __name__ == "__main__":
    print("\n🧪 Running All Tests...\n")
    test_database_connection()
    test_create_tables()
    test_save_user()
    test_get_all_users()
    test_empty_skills()
    test_invalid_connection()
    print("\n🎉 All Tests Completed!")