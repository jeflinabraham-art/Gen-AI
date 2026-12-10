import os
from dotenv import load_dotenv

def get_llm():
    load_dotenv()
    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

    if provider == "openai":
        return _create_openai_llm()

    if provider == "gemini":
        return _create_gemini_llm()

    raise ValueError(
        f'Unknown LLM_PROVIDER: {provider}, Use "openai" or "gemini" in your .env file.'
    )

def _create_openai_llm():
    from langchain_openai import ChatOpenAI

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. Add it to your .env file."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    llm = ChatOpenAI(
        model=model,
        api_key=api_key,
        temperature=0,
    )
    return llm


def _create_gemini_llm():
    from langchain_google_genai import ChatGoogleGenerativeAI

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to your .env file."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash").strip()

    llm = ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        max_retries=6,
    )
    return llm
