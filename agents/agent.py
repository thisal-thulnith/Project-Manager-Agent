from langgraph.prebuilt import create_react_agent
from agents.tools import sprint_planner, compare_sprint_plan_updates
from langchain_openai import ChatOpenAI
from prompts import get_prompts



model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0, max_tokens=1000)

sprint_planner_agent = create_react_agent(
    model= model,
    tools=[sprint_planner],
    prompt=get_prompts("sprint_planner_agent"),
    name="sprint_planner_agent",
)


compare_sprint_plan_agent = create_react_agent(
    model=model ,
    tools=[compare_sprint_plan_updates ],
    prompt=get_prompts("compare_sprint_plan_agent"),
    name="compare_sprint_plan_agent",
)