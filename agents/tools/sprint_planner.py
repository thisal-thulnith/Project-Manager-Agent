import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool



load_dotenv()

@tool
def sprint_planner(solution_document: str) -> str:
    """ Generates a Sprint Plan based on a provided solution document."""
    llm = ChatOpenAI()

    prompt_template = [
        ("system", 
        "You are an expert Agile Product Manager and Scrum Master. Your task is to take a given solution document and write a clear, actionable Sprint Plan.\n\n"
        "The Sprint Plan must be structured and should include the following sections:\n\n"
        "1. **Sprint Goal**\n"
        "2. **Sprint Timeframe** (Sprint start date and end date, or Sprint duration — infer or assume if not explicitly provided)\n"
        "3. **User Stories or Tasks** (with acceptance criteria, if possible)\n"
        "4. **Estimated Effort** (Story Points or time estimates per task)\n"
        "5. **Dependencies and Risks**\n"
        "6. **Deliverables**\n"
        "7. **Team Members or Roles Involved** (if inferable)\n\n"
        "Write the Sprint Plan in a professional, well-structured format suitable for sharing with an Agile development team. If the solution document lacks some information, make reasonable assumptions and clearly note them."),
        
        ("human", 
        "Here is the solution document:\n\n{input}\n\n"
        "Please generate a complete Sprint Plan based on this document, following the structure described."),
    ]


    prompt = ChatPromptTemplate.from_messages(prompt_template)


    sprint_planner_chain= (
        {"input": RunnablePassthrough()} |
        prompt |
        llm |
        StrOutputParser() 
    )

    sprint_plan = sprint_planner_chain.invoke({"input": solution_document})
        
    with open("uploads/sprint_plans/sprint_plan.md", "w") as file:
        file.write(sprint_plan)

    return sprint_plan


if __name__ == "__main__":
    solution_document = """
    This is a sample solution document for a project. It outlines the key features and requirements for the upcoming sprint.
    The project aims to develop a web application with user authentication, data visualization, and real-time notifications.
    """
    
    sprint_plan = sprint_planner(solution_document)
    print(sprint_plan)