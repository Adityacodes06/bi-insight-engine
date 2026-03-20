from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

# Debug line — run once to confirm key is loading
print("KEY FOUND:", os.getenv("GROQ_API_KEY"))

def get_agent():
    db = SQLDatabase.from_uri("sqlite:///data/db/bi_engine.db")
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )
    
    agent = create_sql_agent(
        llm=llm,
        db=db,
        verbose=True,
        agent_type="openai-tools"
    )
    
    return agent