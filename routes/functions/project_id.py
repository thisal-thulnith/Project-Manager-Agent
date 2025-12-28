from config.schema import Project
from utils.config import make_database_session

USER_ID_PREFIX = "RAI"
USER_ID_DIGITS = 4
ID_PREFIX = "RISE"
ID_DIGITS = 4




def generate_next_project_id(last_id: str) -> str:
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

def get_last_project_id() -> str:
    """Get the last project ID from the database"""
    session = make_database_session()
    try:
        # Get the latest project ID
        last_project = session.query(Project).order_by(Project.created_at.desc()).first()
        return last_project.id if last_project else None
    except Exception as e:
        print(f"Error getting last project ID: {e}")
        return None
    finally:
        session.close()
