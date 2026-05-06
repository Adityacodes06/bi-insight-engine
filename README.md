# LLM-Powered Business Intelligence Insight Engine

An AI-powered BI tool that lets you query any dataset in plain English 
and get structured business insight reports automatically.

## Features
- Natural language to SQL queries
- Auto-generated business insight reports
- Upload your own CSV files
- Insight memory and search
- Clean Streamlit dashboard

## Setup

1. Clone the repo
2. Create a virtual environment
```
   python -m venv bi_engine
   bi_engine\Scripts\activate
```
3. Install dependencies
```
   pip install -r requirements.txt
```
4. Create a `.env` file and add your Groq API key
```
   GROQ_API_KEY=your_key_here
```
5. Load the default data
```
   python data/load_data.py
```
6. Run the app
```
   streamlit run app_ui.py
```

## Tech Stack
- Python, Streamlit
- LangChain, Groq (LLaMA 3.3)
- SQLite, FAISS
- Pandas

*Automated maintenance update: 2026-05-06 18:14:25*
