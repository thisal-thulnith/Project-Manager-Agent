from langgraph_supervisor import create_supervisor
from .agent import sprint_planner_agent, compare_sprint_plan_agent
from .projects_agent import weekly_user_update_agent , check_project_progress_agent 
from .general_info_agent import general_info_agent
from .summary_work_agent import weekly_update_summarizer_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv  
from langgraph.checkpoint.memory import InMemorySaver
from prompts import get_prompts


load_dotenv()

model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0, max_tokens=1000)

memory = InMemorySaver()


class ProjectManager(object):
    def __init__(self):
        self.supervisor_agent= create_supervisor(
            agents=[ compare_sprint_plan_agent, weekly_user_update_agent,check_project_progress_agent , general_info_agent,weekly_update_summarizer_agent, sprint_planner_agent],
            model = model,
            prompt=get_prompts("supervisor_agent"),
            add_handoff_back_messages=True,
            output_mode="full_history",
        )
                
        self.graph= self.__build_graph()
        
        
    def __build_graph(self):
        return self.supervisor_agent.compile(
            checkpointer=memory
        )


    async def ainvoke(self, question: str, thread_id: str, user_id: str):
        try:
            response = ""        
            config = {"configurable": {"thread_id": thread_id, "user_id": user_id}}

            async for chunk in self.graph.astream(
                {
                    "messages": [("user", question)],
                },
                config=config,
                stream_mode="values",        
            ):
                if chunk["messages"]:
                    response = chunk["messages"][-1].content
            
            if response:
                final_response = response
            else:
                final_response = "Please Try again later"        
            return final_response
        
        except Exception as e:
            print(e)    
            return "An error occurred while processing your request. Please try again later."


