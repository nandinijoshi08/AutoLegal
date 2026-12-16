from google import genai
import json 
import os
from dotenv import load_dotenv


def _create_genai_client():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to the .env file.")
    return genai.Client(api_key=api_key)

# method to load glossary JSON file
def load_glossary():
    try:
        with open("utils/legal_glossary.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
 
# method to generate summary of uploaded contract
def generate_summary(contract_text):
    client = _create_genai_client()

    prompt = f"""
    Summarize the following contract into plain English for a non-lawyer. Just return the summary.
    Focus on:
    - Main purpose of the contract
    - Responsibilities of each party
    - Payment Terms
    - Duration
    - Termination conditions
    - Any unusual or risky clauses

    Contract:
    {contract_text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents= {prompt})
    return response.text
