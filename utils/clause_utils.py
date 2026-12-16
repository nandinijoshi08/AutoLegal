import re
import os
from google import genai
from dotenv import load_dotenv


def _create_genai_client():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to the .env file.")
    return genai.Client(api_key=api_key)

# method to extract clauses from contract for detection
def split_into_clauses(text: str) -> list:
    text = re.sub(r'\n+', '\n', text) #replaces multiple line breaks with a single one (\n+ to \n)
    text = text.replace('\n', ' ') #flatten to one line

    patterns = [
            r'(?<!\w)([0-9]{1,2}\.)(?=\s)', #numbered pattern - Matches "1.", "2.", etc.
            r'(?<!\w)(\([a-zA-Z]\))(?=\s)', #lettered pattern - Matches "(a)", "(B)", etc.
            r'(?<!\w)((?:[A-Z][A-Z ]{2,}))(?!\w)' #caps heading pattern - Matches all caps like "TERMINATION"
    ]

    for pattern in patterns:
        text = re.sub(pattern, r'\n\1', text)
        
    chunks = [clause.strip() for clause in text.split('\n') if len(clause.strip()) > 30]

    return chunks

# clause detection method
def classify_clause(clause_text: str) -> str:
    client = _create_genai_client()
    prompt = f"You are a legal assistant. Your task is to identify the type of legal clause provided.\n Please respond with only the clause type, such as 'Confidentiality Clause' or 'Indemnity Clause'.\n\n Clause: {clause_text}."

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents= {prompt}
        )
        return response.text
    except Exception as e:
        if "429" in str(e):
            return "Rate limit reached. Please wait a few minutes."
        return f" Error: {str(e)}"
