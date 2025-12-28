from fastapi import UploadFile
from langchain_community.chat_models import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import tool
from datetime import datetime
import os
import shutil
from utils.config import make_database_session
from config.schema import Project
from sqlalchemy import func


from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from datetime import datetime


from langchain.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader , UnstructuredFileLoader
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import (
    UnstructuredFileLoader,
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
)


USER_ID_PREFIX = "RAI"
USER_ID_DIGITS = 4
ID_PREFIX = "RISE"
ID_DIGITS = 4




def sprint_planner(project_id: str) -> str:
    """Generates a Sprint Plan based on a provided solution document."""
    # 1) Locate the solution document on disk
    base = f"uploads/solution_documents/{project_id}_solution_document"
    for ext, loader_cls in [
        (".pdf", PyPDFLoader),
        (".txt", TextLoader),
        (".docx", Docx2txtLoader),
    ]:
        path = base + ext
        if os.path.exists(path):
            loader = loader_cls(path)
            break
    else:
        return f"Error: No solution document found for project {project_id} in PDF, TXT or DOCX."

    # 2) Load and concatenate text
    docs = loader.load()        # list of Document
    text = "\n\n".join(d.page_content for d in docs).strip()
    if not text:
        return f"Error: Document for {project_id} could not be read."

    # 3) Build the chat prompt
    prompt_template = [
        ("system",
         "You are an expert Agile Product Manager and Scrum Master. "
         "Your task is to take a given solution document and write a clear, actionable Sprint Plan.\n\n"
         "The Sprint Plan must include:\n"
         "1. Sprint Goal\n2. Sprint Timeframe\n3. User Stories or Tasks\n"
         "4. Estimated Effort\n5. Dependencies and Risks\n6. Deliverables\n"
         "7. Team Members or Roles Involved\n\n"
         "If info is missing, make reasonable assumptions and note them."),
        ("human",
         "Here is the solution document:\n\n{input}\n\n"
         "Generate a complete Sprint Plan following the structure."),
    ]
    prompt = ChatPromptTemplate.from_messages(prompt_template)

    # 4) Invoke the chain
    llm = ChatOpenAI()
    chain = (
        {"input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    sprint_plan = chain.invoke({"input": text})

    # 5) Persist to disk
    os.makedirs("uploads/sprint_plans", exist_ok=True)
    out_path = f"uploads/sprint_plans/{project_id}_sprint_plan.md"
    with open(out_path, "w") as f:
        f.write(sprint_plan)

    return sprint_plan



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
        last_project = session.query(Project).order_by(Project.project_id.desc()).first()
        return last_project.project_id if last_project else None
    except Exception as e:
        print(f"Error getting last project ID: {e}")
        return None
    finally:
        session.close()



async def create_project(
    user_id: str,
    project_name: str,
    project_description: str,
    uploaded_file: UploadFile,
) -> str:
   
    session = make_database_session()
    
    try:
        print(f"Creating project for user: {user_id}")  # Debug log
        print(f"Project Name: {project_name}")  # Debug log
        print(f"Project Description: {project_description}")  # Debug log   

        assignee = "RAI0005"
        reporter = "RAI0001"
        # Generate next project ID
        last_id = get_last_project_id()
        print(f"Last project ID: {last_id}")  # Debug log
        new_project_id = generate_next_project_id(last_id)
        
        print(f"Generated new project ID: {new_project_id}")  # Debug log

        _, file_extension = os.path.splitext(uploaded_file.filename)
        print(f"Uploaded file extension: {file_extension}")  # Debug log

        

        try:

            file_path = f"uploads/solution_documents/{new_project_id}_solution_document{file_extension}"
            
            with open(file_path, "wb") as f:
                print(f"Saving uploaded file to: {file_path}")  # Debug log
                content = await uploaded_file.read()
                f.write(content)
        except Exception as e:
            print(f"Error saving uploaded file: {e}")
            
        # Create project record
        try:
            new_project = Project(
                project_id=new_project_id,
                project_name=project_name,
                description=project_description,
                assignee=assignee,
                solution_document_path=file_path,  # Path to the uploaded file
                reporter=user_id,  # Default reporter
                created_by=user_id,  # Default creator
                status="Created",  # Default status
                created_at=datetime.now(),
                
            )
            print(f"New project object created: {new_project}")  # Debug log
            
            session.add(new_project)
            session.commit()
        except Exception as e:
            print(f"Error creating project record: {e}")
            return f"Error creating project record: {str(e)}" 
        
        try:
            sprint_plan = sprint_planner(new_project_id)
            print(f"Project {new_project_id} created successfully.") 
            print(sprint_plan)
        except Exception as e:
            print(f"Error generating sprint plan: {e}")
            return f"Error generating sprint plan: {str(e)}"
        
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




def create_new_project(query:str , userid:str) -> str:
    """
    Create a new project with auto-generated project ID and handle solution document.
    
    Args:
        query: The query containing project details
        userid: The user ID of the person creating the project
    
    Returns:
        A string indicating the result of the project creation
    """
    session = make_database_session()
    try:
        # Generate next project ID
        last_project_id = get_last_project_id()
        next_project_id = generate_next_project_id(last_project_id)

        # Create new project instance
        new_project = Project(
            id=next_project_id,
            name=query,
            description="",
            created_by=userid,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        # Add to session and commit
        session.add(new_project)
        session.commit()

        return f"Project '{new_project.name}' created successfully with ID {new_project.id}."
    except Exception as e:
        session.rollback()
        return f"Error creating project: {str(e)}"
    finally:
        session.close()