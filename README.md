# 📝 Text Summarization App

A modern web application for summarizing law cases, business reports, and general text using a pretrained **BART model**. 

## 🚀 Quick Start

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Setup Tesseract (for OCR)**:
Make sure Tesseract OCR is installed on your system.
- **Windows**: Customize path in `config.py` if needed.
- **Linux**: `sudo apt install tesseract-ocr`

3. **Run the App**:
```bash
streamlit run streamlit_app.py
```

## ✨ Key Features

- **Multi-Modal Input**: Supports Text Paste, PDF Upload, and Image (OCR) processing.
- **Adaptive Length**: Summary length automatically adjusts based on input token count.
- **Save & Export**: Store your summaries locally in `data/summaries.json`.
- **Modern UI**: Built with Streamlit for a fast, responsive responsive experimental experience.
- **FastAPI Backend**: Included but optional for general UI usage.

## 📂 Project Structure

- `streamlit_app.py`: Main UI entry point.
- `app/services/`: Core logic (Summarization, PDF, OCR, Storage).
- `app/main.py`: FastAPI backend application.
- `config.py`: Central settings (Model, Paths, Logging).

## 📄 License
Open source and available for any use!
