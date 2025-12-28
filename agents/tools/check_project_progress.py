from sqlalchemy import Column, Row, String, Integer, DateTime , ForeignKey , Text , Enum, Boolean
from sqlalchemy.orm import relationship,declarative_base
from sqlalchemy.sql import func
from langchain_core.tools import tool
from config.schema import Document
import enum
import os 
import psycopg2
import json
from dotenv import load_dotenv
load_dotenv()
from utils.database_conn import connect_to_database  , make_database_session
from config.schema import Project, User, StatusUpdate 
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableConfig
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_core.documents import Document
from .project_infromation import get_the_project_from_project_list




conn = connect_to_database()
cursor = conn.cursor()
session = make_database_session()


def get_solution_document(projectname: str) -> str:

    project_id = get_the_project_from_project_list(projectname)
    if not project_id:
        return f"No project found with name {projectname}."
    print(f"Fetching solution document for project ID: {project_id}")
    markdown_file_path = f"uploads/sprint_plans/{project_id}_sprint_plan.md"
    loader = UnstructuredMarkdownLoader(markdown_file_path)
    try:
        documents = loader.load()
        if not documents:
            return f"No solution document found for project {project_id}."
        
        content = "\n".join([doc.page_content for doc in documents])
        print(f"Loaded solution document for project {project_id}: {content}")  # Print first 100 characters for brevity
        return content
    except FileNotFoundError:
        return f"No solution document found for project {project_id}."
    except Exception as e:
        return f"Error loading solution document: {str(e)}"


def compare_project_progress_updates(project_updates_str : str , solution_document : str) -> str:
    "Compares a Sprint Plan with Weekly Updates to generate a Project Status Update."
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0, max_tokens=1000)

    prompt_template = [
        ("system",
        "You are an expert Agile Coach and Project Manager. Your task is to analyze a project Sprint Plan ansd its corresponding Weekly Updates to evaluate the current progress of the project.\n\n"
        "From this analysis, provide a clear and concise **Project Status Update** that includes:\n\n"
        "1. **Progress Comparison** – Compare what was planned in the Sprint Plan with what has actually been completed in the Weekly Updates.\n"
        "2. **Completion Percentage** – Estimate how much of the project is finished (as a percentage).\n"
        "3. **Work Completed** – List completed tasks or user stories.\n"
        "4. **Work Remaining** – List remaining or delayed tasks.\n"
        "5. **Risks or Blockers** – Note any issues that might affect progress.\n"
        "6. **Overall Project Status** – in detail  explain  if the project is on track, at risk, or behind.\n\n"
        "Make reasonable inferences if details are missing, and clearly note any assumptions."),
        
        ("human",
        "Sprint Plan:\n\n{solution_document}\n\n"
        "Weekly Updates:\n\n{project_updates_str}\n\n"
        "Please provide a project status update based on the comparison. return the project updates as well "),
    ]

    print(f"tool for the compare project progress is in action")


    prompt = ChatPromptTemplate.from_messages(prompt_template)

    compare_chain= (
        {"solution_document": RunnablePassthrough(), "project_updates_str": RunnablePassthrough()} |
        prompt |
        llm |
        StrOutputParser() 
    )

    compare = compare_chain.invoke({"solution_document": solution_document, "project_updates_str": project_updates_str})

    return compare






@tool
def compare_project_progress(projectname: str ) -> str:
    """
    "provides the updates on the project progress .Compares a Sprint Plan with updates in the projects updates  to generate a Project Status Update."
    """
    print(f"tool for the compare project progress is in action\n\n")
    project_id = get_the_project_from_project_list(projectname)
    if not project_id:
        return f"No project found with name {projectname}."
    
    
    project_updates = session.query(StatusUpdate).filter(StatusUpdate.project_id == project_id).all()
    if not project_updates:
        return f"No updates found for project {project_id}."
    
    project_updates_list = []
    for update in project_updates:
        update_str = f"Update ID: {update.project_id}, Content: {update.content}, Created At: {update.created_at}"
        project_updates_list.append(update_str)
    project_updates_str = "\n".join(project_updates_list)

    print(f"Project Updates: {project_updates_str}")


    solution_document = get_solution_document(project_id)
    if not solution_document:
        solution_document = "No solution document found for this project."

    project_status_update = compare_project_progress_updates(project_updates_str, solution_document)
    return project_status_update





    
@tool
def get_sprint_plan(projectname: str, config:RunnableConfig) -> str:
    """
    Get the sprint plan for a specific project.
    """
    
    user_id = config.configurable.get("user_id", None)
    
    print(f"User ID: {user_id}")

    print(f"Getting sprint plan for project: {projectname} \n\n")
    project_id = get_the_project_from_project_list(projectname)
    if not project_id:
        return f"No project found with name '{projectname}'."
    print(f"Getting sprint plan for project ID: {project_id}")
    print(f"Getting sprint plan for project: {projectname}")
    project_id = get_the_project_from_project_list(projectname)
    if not project_id:
        return f"No project found with name '{projectname}'."
    
    markdown_file_path = f"uploads/sprint_plans/{project_id}_sprint_plan.md"
    
    if not os.path.exists(markdown_file_path):
        return f"No sprint plan found for project {project_id}."
    
    try:
        loader = UnstructuredMarkdownLoader(markdown_file_path)
        documents = loader.load()
        content = "\n".join([doc.page_content for doc in documents])
        print(f"Loaded sprint plan for project {project_id}: {content[:100]}... \n\n")  # Print first 100 characters for brevity
        return content
    except Exception as e:
        return f"Error loading sprint plan: {str(e)}"





