from langchain_google_genai import ChatGoogleGenerativeAI

from app.config.env import settings

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=settings.GEMINI_API_KEY
)

llm_lite = ChatGoogleGenerativeAI(
    model="gemini-flash-lite-latest",
    api_key=settings.GEMINI_API_KEY
)
