
import os
import requests


def generate_answer(question, context):

    if not context:
        return (
            "Sorry, I couldn't find reliable information "
            "about this question in the Cynbit knowledge base. "
            "Please contact a human representative."
        )

    api_key = os.getenv("GROQ_API_KEY")

    # Free mode without API key
    if not api_key:

        return (
            "Here is the relevant information "
            "from Cynbit's knowledge base:\n\n"
            + context
            + "\n\nPlease contact Cynbit for more details."
        )

    prompt = f"""
You are Cynbit's AI Business Assistant.

Answer the customer using ONLY the information below.

Rules:
1. Never invent company services.
2. Never invent prices.
3. Never make false promises.
4. Keep answers professional and simple.
5. If information is missing, say so.

COMPANY INFORMATION:
{context}

CUSTOMER QUESTION:
{question}

Provide your answer:
"""

    try:

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",

            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },

            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.2
            },

            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        return result["choices"][0]["message"]["content"]

    except requests.RequestException:
        return (
            "AI service is temporarily unavailable. "
            "Please try again later."
        )
