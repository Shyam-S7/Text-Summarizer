from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.models import (
    SummarizeRequest,
    SummarizeResponse,
    SaveSummaryRequest,
    SaveSummaryResponse,
    SummariesResponse
)
from app.services.summarizer import get_summarizer
from app.services.pdf_processor import get_pdf_processor
from app.services.ocr_service import get_ocr_service
from app.services.storage import get_storage
import os

app = FastAPI(title="Text Summarization API", version="1.0.0")

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    """Serve the frontend HTML file."""
    frontend_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(frontend_file):
        return FileResponse(frontend_file, media_type="text/html")
    return {"message": "Text Summarization API", "status": "running"}


@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize_text(request: SummarizeRequest):
    """Summarize text input."""
    try:
        # Check if text is too long
        if len(request.text) > 5000:
            raise HTTPException(status_code=400, detail="Text is too long. Please limit to 5000 characters.")
        
        summarizer = get_summarizer()
        summary = summarizer.summarize(request.text)
        
        return SummarizeResponse(
            summary=summary,
            original_length=len(request.text.split()),
            summary_length=len(summary.split())
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@app.post("/api/summarize-pdf", response_model=SummarizeResponse)
async def summarize_pdf(file: UploadFile = File(...)):
    """Extract text from PDF and summarize it."""
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")
        
        # Read PDF content
        pdf_content = await file.read()
        
        # Extract text from PDF
        pdf_processor = get_pdf_processor()
        extracted_text = pdf_processor.extract_text(pdf_content)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        # Summarize extracted text
        summarizer = get_summarizer()
        summary = summarizer.summarize(extracted_text)
        
        return SummarizeResponse(
            summary=summary,
            original_length=len(extracted_text.split()),
            summary_length=len(summary.split())
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF processing failed: {str(e)}")


@app.post("/api/summarize-image", response_model=SummarizeResponse)
async def summarize_image(file: UploadFile = File(...)):
    """Extract text from image using OCR and summarize it."""
    try:
        # Validate file type
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image content
        image_content = await file.read()
        
        # Extract text using OCR
        ocr_service = get_ocr_service()
        extracted_text = ocr_service.extract_text(image_content)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from image")
        
        # Summarize extracted text
        summarizer = get_summarizer()
        summary = summarizer.summarize(extracted_text)
        
        return SummarizeResponse(
            summary=summary,
            original_length=len(extracted_text.split()),
            summary_length=len(summary.split())
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image processing failed: {str(e)}")


@app.post("/api/save-summary", response_model=SaveSummaryResponse)
async def save_summary(request: SaveSummaryRequest):
    """Save a summary to storage."""
    try:
        storage = get_storage()
        summary_id = storage.save_summary(
            summary=request.summary,
            input_type=request.input_type,
            original_text=request.original_text
        )
        
        return SaveSummaryResponse(
            id=summary_id,
            message="Summary saved successfully",
            timestamp=storage.get_summary_by_id(summary_id).timestamp
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save summary: {str(e)}")


@app.get("/api/summaries", response_model=SummariesResponse)
async def get_summaries(limit: int = 50):
    """Get all saved summaries."""
    try:
        storage = get_storage()
        summaries = storage.get_summaries(limit=limit)
        
        return SummariesResponse(
            summaries=summaries,
            total=len(summaries)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve summaries: {str(e)}")


@app.get("/api/summaries/{summary_id}")
async def get_summary_by_id(summary_id: str):
    """Get a specific summary by ID."""
    try:
        storage = get_storage()
        summary = storage.get_summary_by_id(summary_id)
        
        if not summary:
            raise HTTPException(status_code=404, detail="Summary not found")
        
        return summary
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve summary: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT
    uvicorn.run(app, host=API_HOST, port=API_PORT)

