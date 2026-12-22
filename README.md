# AI Document Search using RAG

A document intelligence application that enables users to upload PDF files and retrieve relevant information using semantic search and Retrieval-Augmented Generation (RAG) techniques.

The system extracts text from PDF documents, splits it into smaller chunks, converts the chunks into vector embeddings, and indexes them using FAISS. When a user submits a query, the system converts the query into an embedding and retrieves semantically relevant document chunks.

This project explores document processing, neural text embeddings, vector similarity search, and the retrieval component of a RAG pipeline.

## Features

- **PDF Upload:** Accepts PDF documents through a REST API.
- **Text Extraction:** Extracts document text using PyMuPDF.
- **Text Chunking:** Splits extracted text into smaller segments for efficient retrieval.
- **Semantic Embeddings:** Uses Sentence Transformers to represent text as numerical vectors.
- **Vector Indexing:** Stores and searches embeddings using FAISS.
- **Semantic Search:** Retrieves relevant document chunks based on query similarity.
- **REST API:** Implements backend endpoints using FastAPI.
- **Reusable Search Pipeline:** Organizes document indexing and retrieval into a Python class.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| FastAPI | REST API development |
| PyMuPDF | PDF text extraction |
| Sentence Transformers | Text embedding generation |
| FAISS | Vector indexing and similarity search |
| NumPy | Numerical vector processing |
| Uvicorn | ASGI server |

## Architecture

```text
             PDF Document
                   |
                   v
           PDF Text Extraction
               (PyMuPDF)
                   |
                   v
              Text Chunking
                   |
                   v
          Embedding Generation
          (Sentence Transformers)
                   |
                   v
             FAISS Index
                   |
                   v
              Vector Search
                   ^
                   |
              User Query
                   |
                   v
          Query Embedding
                   |
                   v
       Relevant Document Chunks
```

The retrieval pipeline finds relevant document content using vector similarity. An LLM can be connected to the retrieved chunks to generate contextual answers as the next stage of the RAG workflow.

## How It Works

1. **Upload:** The user uploads a PDF document through the FastAPI endpoint.
2. **Extract:** PyMuPDF extracts the text from the PDF.
3. **Chunk:** The extracted text is divided into smaller chunks.
4. **Embed:** Sentence Transformers converts the chunks into vector embeddings.
5. **Index:** FAISS stores the vectors for efficient similarity search.
6. **Query:** The user's question is converted into a vector using the same embedding model.
7. **Retrieve:** FAISS returns the most relevant chunks for the query.

## Project Structure

```text
AI-Document-Search/
├── backend/
│   ├── app.py
│   ├── vector.py
│   └── requirements.txt
├── README.md
└── .gitignore
```

*Update the structure to match your actual repository files.*

## Getting Started

### Prerequisites

- Python 3.11 or a compatible version supported by the dependencies
- pip
- Git

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Document-Search
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your repository's URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

If `requirements.txt` is inside the `backend` folder:

```bash
pip install -r backend/requirements.txt
```

Ensure it includes the dependencies used by your implementation, such as:

```text
fastapi
uvicorn
python-multipart
pymupdf
sentence-transformers
faiss-cpu
numpy
```

### 4. Run the application

If `app.py` is inside `backend` and defines a FastAPI instance named `app`, run this command from the repository root:

```bash
uvicorn backend.app:app --reload
```

Adjust the module path if your entry-point filename or package structure differs.

### 5. Open the API documentation

Once the server starts, open:

**Swagger UI:** `http://127.0.0.1:8000/docs`

Use the interactive documentation to test the PDF upload and search endpoints implemented by the application.

## Example Workflow

**Input:** A PDF containing college information, technical documentation, or study materials.

**Query:** "What are the main topics covered in this document?"

**Output:** The system retrieves the document chunks that are most semantically similar to the query.

The actual retrieved results depend on the document content, chunking strategy, embedding model, and search configuration.

## Current Scope

The current focus is on PDF processing, embedding generation, vector indexing, and semantic retrieval.

An additional LLM generation layer can use retrieved chunks to formulate natural-language answers grounded in the document. If that layer has not been implemented yet, the current version should be considered the retrieval component of a RAG system.

## Future Enhancements

- Integrate an LLM for context-grounded question answering.
- Support multiple PDF documents and document-specific indexes.
- Persist vector indexes and metadata across application restarts.
- Add source references and page numbers to retrieved results.
- Improve chunking using sentence boundaries and configurable overlap.
- Develop a React frontend for document upload and conversational search.
- Add retrieval evaluation and document access controls.

## Learning Outcomes

- PDF text extraction and preprocessing.
- Neural text embeddings and semantic similarity.
- Vector indexing and nearest-neighbor retrieval.
- FastAPI endpoint development.
- Core components of a Retrieval-Augmented Generation pipeline.

## Author

**Karthik**

GitHub: [@Karthi220606](https://github.com/Karthi220606)

## License

Add an appropriate open-source license if you intend to distribute the project for reuse.
