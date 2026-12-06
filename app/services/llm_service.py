
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import GOOGLE_API_KEY
from app.schemas.lead import ExtractedLead

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY was not found in .env")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=GOOGLE_API_KEY,
)

structured_llm = llm.with_structured_output(ExtractedLead)
