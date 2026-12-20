# 📄 DocuMind — AI Document Q&A System (RAG Pipeline)

An end-to-end Retrieval-Augmented Generation (RAG) web application that allows users to upload PDF documents and ask natural-language questions, returning grounded answers with exact page-level citations.

🔗 **Live Demo:** [https://vercel.com/coders-zone11784/rag-project-app](https://your-app.vercel.app)  
⚙️ **Backend API Docs:** [https://rag-project-m3s1.onrender.com/docs](https://your-api.onrender.com/docs)

> **Note:** Hosted on Render's free tier; the first request after inactivity may take ~30–50 seconds to wake up the server.

---

## 🚀 Key Features
- **PDF Ingestion & Chunking:** Extracts page-by-page text using `pypdf` and splits it into overlapping chunks (`500` chars, `100` overlap) to preserve context.
- **Semantic Vector Search:** Converts text into vector embeddings using Gemini Embedding API and performs similarity search via **ChromaDB**.
- **Hallucination Control:** Uses strict prompt grounding so the LLM answers *only* from the uploaded document and declines out-of-context queries.
- **Source Citations:** Displays exact source filenames, page numbers, and hoverable text snippets under every response.

---

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **AI / RAG:** Google Gemini API (`gemini-3.5-flash` & embeddings), LangChain Text Splitters, `pypdf`
- **Vector Database:** ChromaDB
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Deployment:** Render (Backend), Vercel (Frontend)

---

## ⚙️ Architecture Flow
1. **Upload (`/upload`):** User uploads a PDF -> `pypdf` extracts text with page metadata -> split into chunks -> embedded via Gemini API -> stored in ChromaDB.
2. **Query (`/ask`):** User asks a question -> question is embedded -> ChromaDB retrieves top-4 similar chunks -> Gemini generates a cited answer strictly from retrieved context.

---

## 💻 Run Locally

```bash
# 1. Clone the repository
git clone [https://github.com/ImRBanerjee74628/RAG-project.git](https://github.com/ImRBanerjee74628/RAG-project.git)
cd RAG-project

# 2. Create & activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your API key in a .env file
echo GEMINI_API_KEY=your_api_key_here > .env

# 5. Start the FastAPI server
uvicorn backend.main:app --reload