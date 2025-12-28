from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough
from langchain.document_loaders import PyPDFLoader
from .project_infromation import get_the_user_from_userlist
from langchain.tools import tool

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
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_core.documents import Document

conn = connect_to_database()
cursor = conn.cursor()
session = make_database_session()


def get_projects_for_user(username: str):

    # Get user_id from username (implement this function as needed)
    user_id = get_the_user_from_userlist(username)
    if not user_id:
        return f"No user found with username '{username}'."

    # Query projects assigned to this user
    projects = session.query(Project).filter(Project.assignee == user_id).first()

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
    return project_list.project_id

@tool
def compare_sprint_plan_updates(username: str) -> str:
    "Compares a Sprint Plan with Weekly Updates to generate a Project Status Update."

    # Initialize LLM
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0, max_tokens=1000)()

    # Define the prompt structure
    prompt_template = [
        ("system",
         "You are an expert Agile Coach and Project Manager. Your task is to analyze a project Sprint Plan and its corresponding Weekly Updates to evaluate the current progress of the project.\n\n"
         "From this analysis, provide a clear and concise **Project Status Update** that includes:\n\n"
         "1. **Progress Comparison** – Compare what was planned in the Sprint Plan with what has actually been completed in the Weekly Updates.\n"
         "2. **Completion Percentage** – Estimate how much of the project is finished (as a percentage).\n"
         "3. **Work Completed** – List completed tasks or user stories.\n"
         "4. **Work Remaining** – List remaining or delayed tasks.\n"
         "5. **Risks or Blockers** – Note any issues that might affect progress.\n"
         "6. **Overall Project Status** – Briefly summarize if the project is on track, at risk, or behind.\n\n"
         "Make reasonable inferences if details are missing, and clearly note any assumptions."),
        ("human",
         "Sprint Plan:\n\n{sprint_plan}\n\n"
         "Weekly Updates:\n\n{weekly_updates}\n\n"
         "Please provide a project status update based on the comparison."),
    ]

    # Create the ChatPromptTemplate
    prompt = ChatPromptTemplate.from_messages(prompt_template)

    try:
        # Resolve user ID
        user_id = get_the_user_from_userlist(username)
        if not user_id:
            return f"Could not find any records for user '{username}'. Please check the name and try again."

        # Determine current ISO week
        week = datetime.now().isocalendar().week
        #week = week - 1 
        file_path = f"uploads/users/{user_id}/{user_id}_week_{week}.pdf"

        # Load Weekly Update PDF
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
        except Exception as e:
            return f"No update submitted yet by '{username}' for week {week}. A reminder will be sent."

        # Extract page content
        weekly_updates = "\n".join(
            doc.page_content.strip() for doc in documents if doc.page_content.strip()
        )
        if not weekly_updates:
            return f"The file exists but appears to be empty. Please ask '{username}' to review their submission."

        # Load Sprint Plan file
        try:
            project_id = get_projects_for_user(username)
            if not project_id:
                return f"No project found for user '{username}'."
            with open(f"uploads/sprint_plans/{project_id}sprint_plan.md", "r") as file:
                sprint_plan = file.read()
        except Exception as e:
            return f"Could not read the sprint plan file: {e}"

        # Set up the LLM chain
        compare_chain = prompt | llm | StrOutputParser()

        # Invoke chain and return result
        compare = compare_chain.invoke({
            "sprint_plan": sprint_plan,
            "weekly_updates": weekly_updates
        })

        return compare

    except Exception as general_error:
        return f"An unexpected error occurred: {general_error}"
