from langchain_google_genai import ChatGoogleGenerativeAI

from app.config.env import settings

queryLLM = ChatGoogleGenerativeAI(
    model="gemini-flash-lite-latest",
    api_key=settings.GEMINI_API_KEY
)
