import os
import sys
from enum import StrEnum
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from pgvector import Vector
from pgvector.psycopg import register_vector

BASE_DIR = Path(__file__).resolve().parent
load_dotenv()
EMBEDDING_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3.5-flash-lite"

DIMENSION = 768
DATABASE_URL = os.environ['DATABASE_URL']



def index_documents():
    paths =(BASE_DIR / "data"/"docs").glob("*.md")
    path_text =[path.read_text(encoding="utf-8") for path in paths]
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS chunks (
                id SERIAL PRIMARY KEY,
                content TEXT NOT NULL,
                embedding vector({DIMENSION}) NOT NULL
            )
        """)
        register_vector(conn)

        vectors = embed(texts=path_text, task_type="RETRIEVAL_DOCUMENT")
        for text, vector in zip(path_text, vectors):
            conn.execute("""
            INSERT INTO chunks (content, embedding) VALUES (%s, %s)
            """, (text, Vector(vector))
                         )

def search(question:str, top_k:int=3):
    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)
        question_vector = Vector(embed([question], task_type="RETRIEVAL_QUERY")[0])

        return conn.execute("""
            SELECT id, content, embedding <=> %s AS distance
            FROM chunks
            ORDER BY distance 
            LIMIT %s
        """,(question_vector,top_k)).fetchall()



@tool
def search_base(question:str):
    """Ищет дополнительный контекст о проект исходя из вопроса"""
    return get_context(question)

def main():
    if "index" in sys.argv:
        index_documents()
        print("Документы проиндексированы")
        return

    if "agent" in sys.argv:
        agent = create_agent(
            model=llm,
            tools=[search_base],
            system_prompt=SYSTEM_PROMPT + \
            "Перед ответом пользователяю о проекте найди жоп инфу через инсрумент search_base",
        )
    while True:
        question = input("Введите вопрос")
        if "search" in sys.argv:
            for id, content, distance in search(question):
                print(f"ID: {id} | Distance: {distance:.4f}")
                print(content)
                print("-----")
        elif "agent" in sys.argv:
            result = agent.invoke({"messages":[
                {"role":"user","content":question}
            ]})
            print(result)
            print(result["messages"][-1].text)
        else:
            print(answer(question, llm))

if __name__ == "__main__":
    main()