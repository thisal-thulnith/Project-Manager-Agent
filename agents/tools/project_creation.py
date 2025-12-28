from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import tool
from datetime import datetime
import os
import shutil
from utils.config import make_database_session
from config.schema import Project
from sqlalchemy import func


USER_ID_PREFIX = "RAI"
USER_ID_DIGITS = 4
ID_PREFIX = "RISE"
ID_DIGITS = 4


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

@tool
def create_project(
    project_name: str,
    project_description: str,
    solution_document_path: str = None
) -> str:
    """
    Create a new project with auto-generated project ID and handle solution document.
    
    Args:
        project_name: Name of the project
        project_description: Description of the project
        assignee: User assigned to the project
        reporter: User who reported/created the project
        solution_document_path: Path to the solution document file (optional)
    
    Returns:
        Success message with project details
    """
    session = make_database_session()
    
    try:
        assignee = "RAI0005"
        reporter = "RAI0001"
        # Generate next project ID
        last_id = get_last_project_id()
        new_project_id = generate_next_project_id(last_id)
        
        # Create project record
        new_project = Project(
            project_id=new_project_id,
            project_name=project_name,
            project_description=project_description,
            assignee=assignee,
            reporter="RAI0001",  # Default reporter
            created_by="RAI0001",  # Default creator
            status="Created",  # Default status
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        session.add(new_project)
        session.commit()
        
        # Handle solution document if provided
        document_info = ""
        if solution_document_path and os.path.exists(solution_document_path):
            document_info = handle_solution_document(solution_document_path, new_project_id)
        
        success_message = f"""
                            Project Created Successfully!

                            Project Details:
                            - Project ID: {new_project_id}
                            - Project Name: {project_name}
                            - Description: {project_description}
                            - Assignee: {assignee}
                            - Reporter: {reporter}
                            - Status: Open
                            - Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

                                """
        
        return success_message
        
    except Exception as e:
        session.rollback()
        return f"Error creating project: {str(e)}"
    finally:
        session.close()

def handle_solution_document(original_path: str, project_id: str) -> str:
    """
    Handle solution document - rename and move to uploads folder
    
    Args:
        original_path: Original file path
        project_id: Generated project ID
    
    Returns:
        Information about document handling
    """
    try:
        # Create uploads directory if it doesn't exist
        uploads_dir = "uploads"
        os.makedirs(uploads_dir, exist_ok=True)
        
        # Get file extension
        file_extension = os.path.splitext(original_path)[1]
        
        # Create new filename with project ID
        new_filename = f"{project_id}_solution_document{file_extension}"
        new_path = os.path.join(uploads_dir, new_filename)
        
        # Copy and rename the file
        shutil.copy2(original_path, new_path)
        
        return f"""
                    Solution Document:
                    - Original: {os.path.basename(original_path)}
                    - Renamed to: {new_filename}
                    - Saved in: {uploads_dir}/
                    - Full path: {new_path}
                    """
        
    except Exception as e:
        return f"Warning: Could not handle solution document: {str(e)}"




