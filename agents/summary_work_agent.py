from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from agents.tools.weekly_summary import summarize_all_weekly_updates
from prompts import get_prompts


model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)



weekly_update_summarizer_agent = create_react_agent(
    model=model,
    tools=[summarize_all_weekly_updates],
    prompt=get_prompts("weekly_update_summarizer_agent"),
    name="weekly_update_summarizer_agent",
)