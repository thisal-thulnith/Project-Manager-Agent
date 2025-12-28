from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from agents.tools.weekly_updates import weekly_user_update ,last_week_user_update
from agents.tools.check_project_progress import compare_project_progress , get_sprint_plan
from prompts import get_prompts

model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)




weekly_user_update_agent = create_react_agent(
    model=model,
    tools=[weekly_user_update,last_week_user_update],
    prompt=get_prompts("weekly_user_update_agent"),
    name="weekly_user_update_agent",
)



check_project_progress_agent = create_react_agent(
    model=model,
    tools=[compare_project_progress, get_sprint_plan],

    prompt=(
        "You are an expert Agile Project Manager and Scrum Master. "
        "Your two tools are:\n"
        "  • compare_project_progress(project_name): returns the full progress of a given project based on weekly updates\n"
        "  • get_sprint_plan(project_name): generates a complete Sprint Plan for a given project name\n\n"
        "When you receive a user request:\n"
        " 1. If it asks for overall project progress and includes a project name, call:\n"
        "      compare_project_progress(<project_name>)\n"
        " 2. If it asks for a sprint plan for a project, call:\n"
        "      get_sprint_plan(<project_name>)\n"
        " 3. Always invoke the actual tool—do not fabricate or summarize results yourself.\n"
        " 4. Return exactly what the tool returns; do not wrap it in extra JSON or commentary.\n"
        " 5. If the user fails to provide a project name, prompt them: "
        "'Please provide the project name to proceed.'"
        "please return the complete sprint plan for the project is the sprint plan is reuqested"
    ),
    name="check_project_progress_agent",
    
)



