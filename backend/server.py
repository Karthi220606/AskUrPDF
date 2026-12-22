
import pymupdf
from fastapi import FastAPI, UploadFile, File, HTTPException

app = FastAPI()


@app.post("/upload")
async def file_upload(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_bytes = await file.read()

    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")

        text = ""

        for page in doc:
            text += page.get_text() + "\n"

        doc.close()

        chunks = []
        chunk_size = 500
        overlap = 100
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start += chunk_size - overlap

        return {
            "chunks": chunks
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )
