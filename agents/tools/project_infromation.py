from langchain_core.tools import tool
from typing import Annotated
from dotenv import load_dotenv
from utils.database_conn import connect_to_database  , make_database_session
from config.schema import Project, User, StatusUpdate 
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableConfig
from datetime import datetime


load_dotenv()
conn = connect_to_database()
cursor = conn.cursor()
session = make_database_session()

def get_the_user_from_userlist(username: str) -> User:
    """
    Helper function to get the user from the userlist .
    """
    
    print(f"Getting user from userlist... {username}")
    userlist = get_users()
    print(f"Userlist: {userlist}")
    llm = ChatOpenAI()
    
    prompt_template = [
        ("system",
         "You are an intelligent user matching system. Your task is to find the best matching user from the available user list based on the query.\n\n"
         "**Available Users:**\n"
         "{userlist}\n\n"  # Fixed: removed json.dumps() from template
         "**Instructions:**\n"
         "1. Find the best matching user using the Name section based on :\n"
         "   - Exact name match (highest priority)\n"
         "   - Partial name match ()\n"
         "   - Email match (if query contains @ symbol)\n"
         "   - Similar sounding names\n"
         "   - Initials or abbreviations\n\n"
         "only output the user's id as the output only \n"
         "Return ONLY the user email or 'User not found' if no match."),
        
        ("human",
         "Find the best matching user for: {username}")  # Fixed variable name
    ]



    prompt = ChatPromptTemplate.from_messages(prompt_template)

    user_extraction_chain= (
        prompt |
        llm |
        StrOutputParser() 
    )

    user = user_extraction_chain.invoke({
                                            "userlist": userlist,
                                            "username": username 
                                            })
    print(f"Extracted user: {user}")
    return user 

def get_the_project_from_project_list(project_name: str) -> User:
    """
    Helper function to get the user from the userlist .
    """
    print(f"Getting project from project... {project_name}")
    project_List = get_all_projects_information()
    print(f"Project List: {project_List}")
    print(f"projectname: {project_name}")
    llm = ChatOpenAI()
    
    prompt_template = [
        ("system",
         "You are an intelligent project‐matching assistant. Your task is to pick the single best project from the list based on a query name.\n\n"
         "**Available Projects:**\n"
         "{project_list}\n\n"
         "**Instructions:**\n"
         "1. Exact name match (highest priority)\n"
         "2. Partial name match (case‐insensitive)\n"
         "3. Similar sounding names\n\n"
        "only output the Project id as the output only \n"
        "example output: 'RISE1234'\n"
         "Return ONLY the project ID of the best match, or 'Project not found'."
        ),
        ("human",
         "Find the best matching project for: {project_name}")
    ]



    prompt = ChatPromptTemplate.from_messages(prompt_template)

    chain = (
        prompt |
        llm |
        StrOutputParser()
    )

    best_project_id = chain.invoke({
        "project_list": project_List,
        "project_name": project_name
    })
    print(f"Extracted project ID: {best_project_id}")
    return best_project_id


def get_users() -> str:
    """
    Get all users in the system.
    """
    try:
        users = session.query(User).all()
        if not users:
            return "No users found."
        
        # Convert SQLAlchemy objects to readable format
        users_list = []
        for user in users:
            user_str = f"User_id : {user.user_id},  Email: {user.user_email}, Name: {user.user_name}, Role: {user.user_role}"
            users_list.append(user_str)
        
        return "\n".join(users_list)
        
    except Exception as e:

        return f"Error fetching users: {str(e)}"
    
def get_all_projects_information()-> str:

    print("Fetching all projects from the database...")
    project_Data = session.query(Project).all()
    if not project_Data:
        return "No projects found."
    # Convert SQLAlchemy objects to readable format
    project_list = []  
    
    for project in project_Data:
        project_str = f"Project ID: {project.project_id}, Name: {project.project_name}, Description: {project.description}, Assignee: {project.assignee}, Reporter: {project.reporter}, Status: {project.status}, Created At: {project.created_at}"
        project_list.append(project_str)
    project_Data = "\n".join(project_list)
    print(f"Project Data: {project_Data}")
    
    return project_Data



@tool 
def get_all_projects(config:RunnableConfig)-> str:
    """
    Get General information of all ongoing projects infomrations. 
    """
    try:
        user_id = config.get("configurable").get("user_id", None)
        
        
        print(f"User ID: {user_id}")
        
        project_Data = session.query(Project).all()
        if not project_Data:
            return "No projects found."
        # Convert SQLAlchemy objects to readable format
        project_list = []  
        print(f"Project Data: {project_Data}")
        for project in project_Data:
            project_str = f"Project ID: {project.project_id}, Name: {project.project_name}, Description: {project.description}, Assignee: {project.assignee}, Reporter: {project.reporter}, Status: {project.status}, Created At: {project.created_at}"
            project_list.append(project_str)
        project_Data = "\n".join(project_list)
        print(f"Project Data: {project_Data}")
        
        return project_Data
    except Exception as e:
        print(f"Error fetching projects: {str(e.args)}")


@tool
def get_projects_for_user(username: str):
    """
    Get all projects assigned to a user. Returns a list of dictionaries with project_id, project_name, and description.
    """
    # Get user_id from username (implement this function as needed)
    user_id = get_the_user_from_userlist(username)
    if not user_id:
        return f"No user found with username '{username}'."

    # Query projects assigned to this user
    projects = session.query(Project).filter(Project.assignee == user_id).all()

    if not projects:
        return f"No projects assigned to user '{username}'."
    print(f"Projects for user {username}")
    # Prepare output: list of dicts with id, name, and description
    project_list = [
        {
            "project_id": project.project_id,
            "project_name": project.project_name,
            "description": project.description
        }
        for project in projects
    ]

    print(f"Projects for user {username}: {project_list}")
    return project_list


@tool 
def get_project_updates(projectname  : str) -> str:
    """
    Get all   updates for a specific project. return's all the information about the project updates.
    """
    print(f"Getting updates for project: {projectname}")
    project_id = get_the_project_from_project_list(projectname)
    if not project_id:
        return f"No project found with name '{projectname}'."
    print(f"Project ID: {project_id}")
    # project = session.query(Project).filter(Project.project_id == project_id).first()
    # print(f"Project: {project.project_id}")
    
    # if not project:
    #     return f"No project found with name {project_id}."
    
    updates = session.query(StatusUpdate).filter(StatusUpdate.project_id == project_id).all()
    
    if not updates:
        return f"No updates found for project {project_id}."
    
    update_list = []
    for update in updates:
        update_str = f"Update ID: {update.project_id}, Content: {update.content}, Created At: {update.created_at} , updated by: {update.user_id}"
        print(f"Update: {update_str}")
        update_list.append(update_str)
    
    return "\n".join(update_list)

@tool
def post_project_progress_update(
    project_id:Annotated[str, "Project ID"],
    progress_update:Annotated[str, "Progress update content"],
    config:RunnableConfig
):
    """
    Add a progress update to the database for a given project ID.

    Args:
        project_id (str): The project ID to add the update to.
        progress_update (str): The content of the progress update.
        config (RunnableConfig): Contains the user ID of the user making the update.

    Returns:
        str: A success message if the update was added successfully, otherwise an error message.
    """
    try:
        
        print("project progress update tool invoked")
        existing_project=session.query(Project).filter(Project.project_id == project_id).first()

        if not existing_project:
            return f"No project found with ID {project_id}."
        else:
            new_update = StatusUpdate(
                project_id=project_id,
                user_id=config.get("configurable").get("user_id", None),
                content=progress_update
            )
            
            session.add(new_update)
            session.commit()
            session.refresh(new_update)
            
            return f"Progress update added successfully for project {project_id}."
    except Exception as e:
        print(f"Error adding progress update: {str(e.args)}")
        return f"Error adding progress update: {str(e)}"


@tool
def project_status_update(
    project_id : str,
    status : str,
    config : RunnableConfig
):
    """
    Update the status of a project.

    Args:
        project_id (str): The ID of the project to update.
        status (str): The new status to set for the project.
        config (RunnableConfig): Contains the user ID of the user making the update.

    Returns:
        str: A success message if the update was applied successfully, otherwise an error message.
    """
    try:
        print(f"Updating status for project {project_id} to '{status}'")
        user_id = config.get("configurable").get("user_id", None)
        existing_project = session.query(Project).filter(Project.project_id == project_id).first()

        if not existing_project:
            return f"No project found with ID {project_id}."

        existing_project.status = status
        existing_project.updated_by = user_id
        session.commit()
        session.refresh(existing_project)

        return f"Project {project_id} status updated successfully to '{status}'."
    except Exception as e:
        print(f"Error updating project status: {str(e.args)}")
        return f"Error updating project status: {str(e)}"
    
    
def get_user_projects(config:RunnableConfig):
    """
    Retrieve all projects assigned to a specific user.

    Args:
        config (RunnableConfig): A configuration object that should contain 
                                 a "configurable" dictionary with a "user_id" key.

    Returns:
        str: 
            - If projects are found, returns a formatted string listing each project's 
              ID, description, reporter, creation date, and assignee.
            - If no projects are found for the user, returns a message stating so.
            - If an exception occurs, returns an error message with the exception details.
    """
    
    try:
        user_id = config.get("configurable").get("user_id", None)

        user_projects = session.query(Project).filter(Project.assignee == user_id).all()

        if not user_projects:
            return f"No projects found for the user {user_id}"
        
        project_list = []
        for project in user_projects:
            project_str = f"project  ID: {project.project_id}, Content: {project.description},Reports: {project.reporter} Created At: {project.created_at} , updated by: {project.assignee}"
            print(f"Update: {project_str}")
            project_list.append(project_str)

        return "\n".join(project_list)
    except Exception as e:
        return f"Error adding progress update: {str(e)}"


@tool 
def get_user_work_update(config:RunnableConfig):
    """
    Retrieve all work updates submitted by a specific user.

    Args:
        config (RunnableConfig): A configuration object that should contain 
                                 a "configurable" dictionary with a "user_id" key.

    Returns:
        str: 
            - If updates are found, returns a formatted string listing each update's 
              content, creation date, and associated project ID.
            - If no updates are found for the user, returns a message stating so.
            - If an exception occurs, returns an error message with the exception details.
    """
    try:
        user_id = config.get("configurable").get("user_id")

        user_updates = session.query(StatusUpdate).filter(StatusUpdate.user_id==user_id).all()
        today = datetime.now()

        if not user_updates:
            return f"no updates for the user "
        
        work_updates = []
        for update in user_updates:
            update_str = f"Update id : {StatusUpdate.project_id} , content {StatusUpdate.content} updated at , {StatusUpdate.created_at} Project ID : {StatusUpdate.project_id}"
            work_updates.append[update_str]

        return "\n".join(work_updates)
    
    except Exception as e:
        return f"And error occoured {e.args}"
    
    

