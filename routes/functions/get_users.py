from utils.database_conn import make_database_session , connect_to_database
from config.schema import User


conn = connect_to_database()
cursor = conn.cursor()
session = make_database_session()

def get_users(user_email:str) -> str:
    """
    Get all users in the system.
    """
    try:

        session = make_database_session()
        print(f"user email: {user_email}")
        users = session.query(User).all()
        if not users:
            return "No users found."
        
        # Convert SQLAlchemy objects to readable format
        users_list = []
        for user in users:
            print(f"Checking user: {user.user_email}")
            if user.user_email == user_email:
                user_data = {
                    "id": user.user_id,
                    "email": user.user_email,
                    "name": user.user_name,
                    
                }
        session.close()
        print(f"User data found: {user_data}")
        return user_data

    except Exception as e:

        return f"Error fetching users: {str(e)}"