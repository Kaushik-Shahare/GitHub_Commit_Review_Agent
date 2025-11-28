import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def get_google_genai_llm():
    llm = ChatGoogleGenerativeAI(api_key=os.getenv("GOOGLE_GENAI_API_KEY", ""), model="gemini-2.0-flash")
    return llm
