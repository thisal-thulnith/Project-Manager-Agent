import os
from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import List
import shutil
from datetime import datetime 
import uvicorn 
import tempfile

# Add LangChain document loaders
from langchain_community.document_loaders import  TextLoader, Docx2txtLoader
from langchain.document_loaders import PyPDFLoader
from langchain_community.document_loaders import UnstructuredFileLoader

from routes.functions.project_id import generate_next_project_id, get_last_project_id
from utils.database_conn import make_database_session , connect_to_database
from routes.functions.create_project import   create_project

file_router = APIRouter()

import os
from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()



@file_router.post("/upload")
async def upload_file(file: UploadFile):
    try:
        if not file:
            raise HTTPException(status_code=400, detail="No File Provided")
        
        # Read file content
        file_content = await file.read()
        
        # Create uploads directory if it doesn't exist
        os.makedirs("uploads", exist_ok=True)
        
        # Save the original file
        file_name = os.path.join("uploads", file.filename)
        with open(file_name, "wb") as f:
            f.write(file_content)
        
        # Extract text content using LangChain document loaders
        try:
            solution_document = await extract_document_content(file_name, file.filename)
            
            print(f"📄 Processing file: {file.filename}")
            print(f"📝 Extracted content length: {len(solution_document)} characters")
            
            # Generate sprint plan
            sprint_plan = sprint_planner(solution_document)
            
            return JSONResponse(content={
                "message": "File uploaded and sprint plan generated successfully",
                "original_file": file_name,
                "sprint_plan_location": "uploads/sprint_plans/sprint_plan.md",
                "content_length": len(solution_document),
                "sprint_plan_preview": sprint_plan[:500] + "..." if len(sprint_plan) > 500 else sprint_plan
            }, status_code=200)
            
        except Exception as processing_error:
            print(f"❌ Document processing error: {processing_error}")
            return JSONResponse(content={
                "message": "File uploaded but document processing failed",
                "original_file": file_name,
                "error": str(processing_error),
                "suggestion": "Please ensure the file is a valid PDF, Word document, or text file"
            }, status_code=200)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

async def extract_document_content(file_path: str, filename: str) -> str:
    """Extract text content from various document types using LangChain loaders."""
    
    try:
        file_extension = os.path.splitext(filename)[1].lower()
        
        if file_extension == '.pdf':
            # Use PyPDFLoader for PDF files
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            
        elif file_extension in ['.docx', '.doc']:
            # Use Docx2txtLoader for Word documents
            loader = Docx2txtLoader(file_path)
            documents = loader.load()
            
        elif file_extension in ['.txt', '.md', '.text']:
            # Use TextLoader for plain text files
            loader = TextLoader(file_path, encoding='utf-8')
            documents = loader.load()
            
        else:
            # Try UnstructuredFileLoader as fallback
            try:
                loader = UnstructuredFileLoader(file_path)
                documents = loader.load()
            except Exception:
                # Final fallback: try to read as text
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
        
        # Combine all document pages/chunks into a single string
        combined_content = ""
        for doc in documents:
            combined_content += doc.page_content + "\n\n"
        
        if not combined_content.strip():
            raise ValueError("No content could be extracted from the document")
            
        return combined_content.strip()
        
    except Exception as e:
        raise Exception(f"Failed to extract content from {filename}: {str(e)}")

# Keep your existing endpoints unchanged
UPLOAD_DIR = "uploads/users"

@file_router.post("/upload_weekly_update")
async def upload_weekly_update(
    user_id: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        # Get current week number
        current_week = datetime.now().isocalendar().week

        # Extract file extension
        ext = os.path.splitext(file.filename)[-1]

        # New filename format
        new_filename = f"{user_id}_week_{current_week}{ext}"

        # Target directory (e.g., users/12345/)
        user_folder = os.path.join(UPLOAD_DIR, user_id)
        os.makedirs(user_folder, exist_ok=True)

        # Full path for the new file
        file_path = os.path.join(user_folder, new_filename)

        # Save the uploaded file
        file_content = await file.read()
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)

        return {"status": "success", "file_saved_as": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload weekly update: {str(e)}")


@file_router.post("/upload_solution_doument")
async def upload_user_file(
    user_id: str = Form(...),
    project_name: str = Form(...),
    project_description: str = Form(...),
    file: UploadFile = File(...)):
     
    print(f"📂 Uploading solution document for user {user_id} with project name '{project_name}.'")
    project_status = await create_project(
        user_id,
        project_name,
        project_description,
        file 
    )
    
    

    return {"status": "success", "message": "Solution document uploaded successfully"}







app = FastAPI(
    title="File Upload API",
    description="API for uploading files and daily updates",
    version="1.0.0"
)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(file_router, prefix="/api/files", tags=["files"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)