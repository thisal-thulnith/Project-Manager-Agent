from datetime import datetime
import os

from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from utils.database_conn import make_database_session
from config.schema import User

@tool
def summarize_all_weekly_updates(week: str = None) -> str:
    """
    Summarize last week's updates for every user, and list who didn't submit. submit the week weather the week is "this", "last" or None.
    If week is "this", it will use the current week number. If week is "last", it will use the last week number. If week is None, it will use the last week number by default.
    Returns a string with the summaries of all users' weekly updates.
    If a user did not submit an update, their email will be listed in the report.
    The report will be formatted as a string with each user's email and their summary.
    If no updates are found, it will return a message indicating that.
    If any users are missing updates, it will list their emails at the end of the report
    """
    print("Summarizing weekly updates...")
    # pick last week by default
    week = week.lower() if week else None
    if (week == "this"):
        week = datetime.now().isocalendar().week
        print(f"Using current week: {week}")
    elif (week == "last"):
        week = datetime.now().isocalendar().week - 1
        print(f"Using last week: {week}")
    elif (week is None):
        week = datetime.now().isocalendar().week - 1
        print(f"Using default last week: {week}")

    session = make_database_session()
    users = session.query(User).all()
    session.close()
    print(f"Found {len(users)} users.")

    llm = ChatOpenAI()

    prompt_template = [
        ("system",
         "You are a concise project‐update summarizer. Your task is to summarize weekly updates for each user in a clear and concise manner."
         "\n"
         "You will receive a long text containing the weekly update for a user. Your summary should"
         " be concise, highlighting the key points and progress made during the week."
         "\n"
         "If the update is empty or not provided, you should indicate that no update was submitted."
         "\n"),
        
        ("human",
         "Summerize the following in consice and indetail manner  : {update}")  # Fixed variable name
    ]


    prompt = ChatPromptTemplate.from_messages(prompt_template)
    summarizer = prompt | llm | StrOutputParser()

    summaries = []
    missing = []

    for u in users:
        uid = u.user_id
        path = f"uploads/users/{uid}/{uid}_week_{week}.pdf"
        print(f"Processing user {u.user_email} (ID: {uid}) for week {week}...{path}")
        if not os.path.exists(path):
            missing.append(u.user_email)
            continue

        # load PDF
        docs = PyPDFLoader(path).load()
        print (f"Loaded {len(docs)} pages for user {u.user_email}.")
        text = "\n".join(d.page_content.strip() for d in docs if d.page_content.strip())
        print(text[:100] + "...")  # Print first 100 characters for brevity
        if not text:
            missing.append(u.user_email)
            continue

        # generate summary
        summary = summarizer.invoke({"update": text})
        print(f"Summary for {u.user_email}: {summary}...")
        summaries.append(f"{u.user_email}:\n{summary}")

    report = ["Weekly Update Summaries (Week {})\n".format(week)]
    report += summaries or ["No updates found."]
    if missing:
        report += ["\nUsers missing updates: " + ", ".join(missing)]
    return "\n\n".join(report)