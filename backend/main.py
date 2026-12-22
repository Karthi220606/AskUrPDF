
import uuid

import pymupdf
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from vector import Embeddings
from rag import Rag

app = FastAPI()


def create_chunks(text, chunk_size=500, overlap=100):
    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    step = chunk_size - overlap

    while start < len(text):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += step

    return chunks


@app.post("/upload")
async def file_upload(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_bytes = await file.read()
    await file.close()

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty"
        )

    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as doc:
            text = "\n".join(
                page.get_text() for page in doc
            )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    chunks = create_chunks(text)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No extractable text found in PDF"
        )

    document_id = uuid.uuid4().hex

    try:
        embedding = Embeddings()
        embedding.extract_text(chunks)
        embedding.save_index(document_id)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to process and save document"
        )

    return {
        "message": "PDF uploaded and indexed successfully",
        "document_id": document_id,
        "filename": file.filename,
        "total_chunks": len(chunks)
    }


class QuestionRequest(BaseModel):
    document_id: str
    question: str = Field(min_length=1, max_length=5000)
    k: int = Field(default=2, ge=1, le=10)


@app.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        rag = Rag()

        result = rag.ask(
            question=question,
            document_id=request.document_id,
            k=request.k
        )

        return result

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Document not found. Upload the PDF first."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer"
        )
