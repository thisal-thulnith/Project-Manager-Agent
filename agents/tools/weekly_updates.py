from datetime import datetime 
from .project_infromation import get_the_user_from_userlist
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader

from datetime import datetime
from typing import Union


@tool
def weekly_user_update(username: str) -> str:
    """
    You are an expert project manager and communication analyst. A team member has submitted their weekly update. 
     Your task is to summarize the update clearly and concisely but indetail .\n\n
     Provide a high-level summary with:\n"
     1. **Key Achievements** – What was completed this week?\n
     2. **Ongoing Work** – What is currently in progress?\n
     3. **Challenges or Blockers** – What issues or risks were mentioned?\n
     4. **Next Steps** – What is planned for the coming week?\n\n
     Use bullet points where appropriate and keep it business-focused. 
     If information is missing, state 'Not specified'.
     Use this tool to get the weekly updates/work for the users on each week.
     The inputs are the user's name who's weekly update you want to get.
     is there are any links provided in the weekly update, please extract them and return them as well as a must protocol.
    """
    try:
        # Map the username to a user_id
        user_id = get_the_user_from_userlist(username)
        if not user_id:
            return f"Could not find any records for user '{username}'. Please check the name and try again."

        # Determine current week
        week = datetime.now().isocalendar().week
        #week = week - 1 
        file_path = f"uploads/users/{user_id}/{user_id}_week_{week}.pdf"

        # Load PDF contents
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
        except Exception as e:
            print(f"[ERROR] Failed to load PDF: {e}")
            return f"No update submitted yet by '{username}' for week {week}. A reminder will be sent."


        if not documents:
            return f"No update submitted yet by '{username}' for week {week}. A reminder will be sent."

        # Extract and return content
        content = "\n".join(doc.page_content.strip() for doc in documents if doc.page_content.strip())
        if not content:
            return f"The file exists but appears to be empty. Please ask '{username}' to review their submission."

        return f"Here's the weekly update for '{username}' (Week {week}):\n\n{content}"

    except FileNotFoundError:
        return f"No file found for '{username}' for week {week}. They may not have submitted their update yet."
    except Exception as e:
        # Log error internally, return sanitized message
        print(f"[ERROR] Failed to retrieve weekly update: {e}")
        return f"Something went wrong while retrieving the weekly update for '{username}'. Please try again later."



@tool
def last_week_user_update(username: str) -> str:
    """
    You are an expert project manager and communication analyst. A team member has submitted their weekly update. 
     Your task is to summarize the update clearly and concisely but indetail .\n\n
     Provide a high-level summary with:\n"
     1. **Key Achievements** – What was completed this week?\n
     2. **Ongoing Work** – What is currently in progress?\n
     3. **Challenges or Blockers** – What issues or risks were mentioned?\n
     4. **Next Steps** – What is planned for the coming week?\n\n
     Use bullet points where appropriate and keep it business-focused. 
     If information is missing, state 'Not specified'.
     Use this tool to get the weekly updates/work for the users on each week.
     The inputs are the user's name who's weekly update you want to get.
     is there are any links provided in the weekly update, please extract them and return them as well as a must protocol.
    """
    try:
        # Map the username to a user_id
        user_id = get_the_user_from_userlist(username)
        if not user_id:
            return f"Could not find any records for user '{username}'. Please check the name and try again."

        # Determine current week
        week = datetime.now().isocalendar().week
        week = week - 1  # Adjust to last week
        #week = week - 1 
        file_path = f"uploads/users/{user_id}/{user_id}_week_{week}.pdf"

        # Load PDF contents
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
        except Exception as e:
            print(f"[ERROR] Failed to load PDF: {e}")
            return f"No update submitted yet by '{username}' for week {week}. A reminder will be sent."


        if not documents:
            return f"No update submitted yet by '{username}' for week {week}. A reminder will be sent."

        # Extract and return content
        content = "\n".join(doc.page_content.strip() for doc in documents if doc.page_content.strip())
        if not content:
            return f"The file exists but appears to be empty. Please ask '{username}' to review their submission."

        return f"Here's the weekly update for '{username}' (Week {week}):\n\n{content}"

    except FileNotFoundError:
        return f"No file found for '{username}' for week {week}. They may not have submitted their update yet."
    except Exception as e:
        # Log error internally, return sanitized message
        print(f"[ERROR] Failed to retrieve weekly update: {e}")
        return f"Something went wrong while retrieving the weekly update for '{username}'. Please try again later."
