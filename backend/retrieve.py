import os
from dotenv import load_dotenv
from google import genai
import chromadb

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY Not Found! Check the .env file .")

client = genai.Client(api_key=api_key)

chroma_client = chromadb.PersistentClient(path="backend/chroma_db")
collection = chroma_client.get_or_create_collection(name="pdf_documents")


def embed_query(query: str) -> list[float]:
    """Converts the users question to vector (embedding)."""
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query
    )
    return response.embeddings[0].values


def ask_question(query: str, top_k: int = 4) -> dict:
    """After extracting relevant questions from ChromaDB it generates the cited answer from gemini."""

    if collection.count() == 0:
        return {
            "answer": "Still now any PDF isn't uploaded. At first upload the document.",
            "sources": []
        }


    query_embedding = embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]


    context_parts = []
    sources = []
    seen_sources = set()

    for doc, meta in zip(documents, metadatas):
        source_file = meta.get("source", "Unknown")
        page_num = meta.get("page", "?")
        context_parts.append(f"[Source: {source_file}, Page {page_num}]\n{doc}")

        source_key = (source_file, page_num)
        if source_key not in seen_sources:
            seen_sources.add(source_key)
            sources.append({
                "file": source_file,
                "page": page_num,
                "snippet": doc[:150] + "..."  
            })

    context_text = "\n\n---\n\n".join(context_parts)


    prompt = f"""You are a helpful document Q&A assistant.
Answer the user's question using ONLY the provided context below.
If the answer is not present in the context, strictly reply: "I could not find this information in the uploaded document."
Always cite the page number(s) in your answer (e.g., [Page 2]).

Context:
{context_text}

Question: {query}
Answer:"""


    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "answer": response.text,
        "sources": sources
    }


if __name__ == "__main__":
    print("RAG Q&A is Ready! To close this write 'exit'.\n")
    while True:
        user_q = input("Ask Your Question: ").strip()
        if user_q.lower() in ["exit", "quit"]:
            break
        if not user_q:
            continue

        result = ask_question(user_q)
        print("\nAnswer:\n", result["answer"])
        print("\nSources:")
        for src in result["sources"]:
            print(f" - {src['file']} (Page {src['page']})")
        print("-" * 50)