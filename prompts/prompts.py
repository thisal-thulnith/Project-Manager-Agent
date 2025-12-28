import os
from typing import Literal


def get_prompts(agent_name:Literal["sprint_planner_agent", "compare_sprint_plan_agent", "general_info_agent", "supervisor_agent", "weekly_user_update_agent", "weekly_update_summarizer_agent"])->str:
    """
    Retrieves the prompt file for the given agent name.

    Args:
        agent_name (str): The name of the agent.

    Returns:
        str: The contents of the prompt file.
    """
    prompt_file_path = os.path.join("prompts", f"{agent_name}.md")
    with open(prompt_file_path, "r", encoding="utf-8") as file:
        return file.read()
    