from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import sqlite3
import pandas as pd
import os

load_dotenv(dotenv_path=r"C:\Users\Vartika\Desktop\BI analysis\.env")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

def get_all_table_summaries():
    conn = sqlite3.connect("data/db/bi_engine.db")
    cursor = conn.cursor()

    # Get all tables dynamically
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]

    summaries = {}
    for table in tables:
        try:
            df = pd.read_sql(f"SELECT * FROM {table} LIMIT 100", conn)
            summaries[table] = df.describe(include="all").to_string()
        except Exception as e:
            summaries[table] = f"Could not summarise: {e}"

    conn.close()
    return summaries


def generate_hypotheses():
    summaries = get_all_table_summaries()

    # Build a combined string of all table summaries
    combined = ""
    for table_name, summary in summaries.items():
        combined += f"\n--- {table_name.upper()} ---\n{summary}\n"

    prompt = PromptTemplate.from_template("""
You are a senior business analyst. Based on the data summaries below,
generate a structured insight report with the following sections:

1. EXECUTIVE SUMMARY (2-3 sentences)
2. KEY FINDINGS (5 bullet points with specific numbers)
3. ANOMALIES & RISKS (2-3 things that look unusual)
4. RECOMMENDED ACTIONS (3 concrete next steps)

--- DATA SUMMARIES ---
{data}

Be specific, use the numbers from the data, and write in a professional business style.
""")

    chain = prompt | llm

    response = chain.invoke({"data": combined})

    return response.content