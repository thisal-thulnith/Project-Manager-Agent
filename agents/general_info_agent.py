import os 
from datetime import datetime 
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from agents.tools.project_infromation import get_projects_for_user  , get_project_updates , get_all_projects, post_project_progress_update ,project_status_update , get_user_projects , get_user_work_update
from prompts import get_prompts


model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)



general_info_agent = create_react_agent(
    model=model,
    tools=[get_projects_for_user, get_project_updates, get_all_projects, post_project_progress_update, project_status_update , get_user_projects , get_user_work_update,post_project_progress_update ,project_status_update , get_user_projects , get_user_work_update],
    prompt=get_prompts("general_info_agent"),
    name="general_info_agent",
)
