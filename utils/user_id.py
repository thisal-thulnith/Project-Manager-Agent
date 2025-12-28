from utils.config import make_database_session
from config.schema import Project, User

USER_ID_PREFIX = "RAI"
USER_ID_DIGITS = 4
ID_PREFIX = "RISE"
ID_DIGITS = 4

def generate_next_user_id(last_id: str = None) -> str:
    """
    Generates the next user ID.
    Example: If last_id is 'RAI0009', returns 'RAI0010'.
             If last_id is None, returns 'RAI0001'.
    """
    if last_id is None:
        return f"{USER_ID_PREFIX}{str(1).zfill(USER_ID_DIGITS)}"

    try:
        numeric_part = last_id[len(USER_ID_PREFIX):]
        next_number = int(numeric_part) + 1
        return f"{USER_ID_PREFIX}{str(next_number).zfill(USER_ID_DIGITS)}"
    except (ValueError, TypeError, AttributeError):
        print(f"Warning: Invalid last user ID format '{last_id}'. Resetting sequence.")
        print(f"Returning default ID: {USER_ID_PREFIX}{str(1).zfill(USER_ID_DIGITS)}")
        return f"{USER_ID_PREFIX}{str(1).zfill(USER_ID_DIGITS)}"

def generate_next_project_id(last_id: str) -> str:
    """
    Generates the next project ID.
    Example: If last_id is 'RISE0009', returns 'RISE0010'.
             If last_id is None, returns 'RISE0001'.
    """
    if last_id is None:
        return f"{ID_PREFIX}{str(1).zfill(ID_DIGITS)}"

    try:
        numeric_part = last_id[len(ID_PREFIX):]
        next_number = int(numeric_part) + 1
        return f"{ID_PREFIX}{str(next_number).zfill(ID_DIGITS)}"
    except (ValueError, TypeError, AttributeError):
        print(f"Warning: Invalid last ID format '{last_id}'. Resetting sequence.")
        print(f"Returning default ID: {ID_PREFIX}{str(1).zfill(ID_DIGITS)}")
        return f"{ID_PREFIX}{str(1).zfill(ID_DIGITS)}"

def get_last_user_id() -> str:
    """Get the last user ID from the database"""
    session = make_database_session()
    try:
        # Get the latest user ID - adjust field name based on your User model
        last_user = session.query(User).order_by(User.created_at.desc()).first()
        return last_user.user_id if last_user and hasattr(last_user, 'user_id') else None
    except Exception as e:
        print(f"Error getting last user ID: {e}")
        return None
    finally:
        session.close()

def get_last_project_id() -> str:
    """Get the last project ID from the database"""
    session = make_database_session()
    try:
        # Get the latest project ID - fix field name
        last_project = session.query(Project).order_by(Project.created_at.desc()).first()
        return last_project.project_id if last_project else None  # Changed from .id to .project_id
    except Exception as e:
        print(f"Error getting last project ID: {e}")
        return None
    finally:
        session.close()