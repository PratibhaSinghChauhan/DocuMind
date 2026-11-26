import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env
load_dotenv()


def get_groq_client():
    """Initialize and return the Groq client using the environment API key."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Please check your .env file.")
    return Groq(api_key=api_key)


def generate_answer(query: str, search_results: list) -> tuple[str, list[int]]:
    """
    Generate an answer using Groq based strictly on retrieved PDF chunks.

    Args:
        query (str): The user's question.
        search_results (list): List of dicts containing 'page' and 'text' keys from search_pdf().

    Returns:
        tuple[str, list[int]]: The generated answer text and a sorted list of unique source page numbers.
    """
    if not search_results:
        return "I couldn't find any relevant information in the uploaded document to answer that question.", []

    # Combine retrieved chunks into context and collect unique page numbers
    context = ""
    source_pages = sorted(list({result["page"] for result in search_results}))

    for result in search_results:
        context += f"\n--- Page {result['page']} ---\n{result['text']}\n"

    prompt = f"""You are DocuMind, an accurate and helpful PDF question-answering assistant.

Instructions:
- Answer the question using ONLY the provided PDF context below.
- Do not use outside knowledge or make assumptions beyond the text.
- If the answer is not present in the context, state clearly: "The provided document does not contain information to answer this question."
- Use clear formatting (bullet points or short paragraphs) for readability.

PDF Context:
{context}

Question:
{query}
"""

    client = get_groq_client()
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    answer = response.choices[0].message.content
    return answer, source_pages


# Quick standalone test
if __name__ == "__main__":
    from vector_store import create_vector_store, search_pdf

    idx, chks = create_vector_store("sample.pdf")
    res = search_pdf("Who is the President of India?", idx, chks)
    ans, pages = generate_answer("Who is the President of India?", res)
    print(f"Answer:\n{ans}\n\nSources: Pages {pages}")

