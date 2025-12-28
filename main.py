import uvicorn
from fastapi import FastAPI
from routes.chat import chat_router
from routes.file_router import file_router
from routes.auth import auth_router
from fastapi.middleware.cors import CORSMiddleware
from agents.orchestrator import ProjectManager




# from agents.orchestrator import ProjectManager
# from IPython.display import Image, display
# # 1. Instantiate & build the graph
# pm = ProjectManager()
# graph = pm.graph        # this is your compiled StateGraph

# from langchain_core.runnables.graph import MermaidDrawMethod

# # …existing code…
# # 2. Render to PNG bytes, with fallback to Pyppeteer if the API fails
# try:
#     png_bytes = graph.get_graph().draw_mermaid_png()
# except ValueError:
#     png_bytes = graph.get_graph().draw_mermaid_png(
#         draw_method=MermaidDrawMethod.PYPPETEER,
#         max_retries=3,
#         retry_delay=1.0
#     )

# # 3. Write out the file
# with open("orchestrator_architecture.png", "wb") as f:
#     f.write(png_bytes)
# print("✅ orchestrator_architecture.png generated")
# # …existing code…

app = FastAPI(
    title="AI Project Manager",
    description="API for interacting with the chatbot state machine",
    version="1.0.0"
)

# More specific CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000", 
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "http://localhost:5175",
        "https://luxury-strudel-8d150b.netlify.app",
        "https://statuesque-phoenix-65cc24.netlify.app"
        "https://project-manager-agent-fe.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(file_router)

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the AI Project Manager API"}

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "message": "API is running"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )