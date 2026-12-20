import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from google import genai
import chromadb

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found! Check your .env file.")

client = genai.Client(api_key=api_key)

chroma_client = chromadb.PersistentClient(path="backend/chroma_db")
collection = chroma_client.get_or_create_collection(name="pdf_documents")


def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Gemini Embedding API converts the list of texts to vectors."""
    all_embeddings = []
    batch_size = 100 

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=batch
        )
        all_embeddings.extend([emb.values for emb in response.embeddings])

    return all_embeddings


def ingest_pdf(pdf_path: str) -> int:
    """After read, chunk, embed the PDF , it stores to ChromaDB."""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"File Not Found: {pdf_path}")

    filename = os.path.basename(pdf_path)
    reader = PdfReader(pdf_path)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = []
    metadatas = []
    ids = []

    print(f"Reading '{filename}' ({len(reader.pages)} pages)...")

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if not text or not text.strip():
            continue  

        page_chunks = text_splitter.split_text(text)

        for chunk_idx, chunk in enumerate(page_chunks):
            chunks.append(chunk)
            metadatas.append({
                "source": filename,
                "page": page_num
            })
            ids.append(f"{filename}_p{page_num}_c{chunk_idx}")

    if not chunks:
        raise ValueError("No texts extracts from the PDF.")

    print(f"Total {len(chunks)} chunks made. Embeddings are generating...")
    embeddings = get_embeddings(chunks)


    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Success! {len(chunks)} chunks saved to ChromaDB .")
    return len(chunks)

if __name__ == "__main__":
    sample_pdf = "sample.pdf"  
    ingest_pdf(sample_pdf)