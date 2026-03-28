import streamlit as st
from app.services.summarizer import get_summarizer
from app.services.pdf_processor import get_pdf_processor
from app.services.ocr_service import get_ocr_service
from app.services.storage import get_storage
import io

# Custom CSS for better styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Roboto:wght@300;400;500;700&display=swap');
    
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Headers */
    h1 {
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    
    h2 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #374151;
        margin-top: 1.5rem;
    }
    
    h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        color: #4b5563;
    }
    
    /* Text areas */
    .stTextArea textarea {
        font-family: 'Roboto', sans-serif;
        font-size: 14px;
        line-height: 1.6;
    }
    
    /* Buttons */
    .stButton > button {
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        border-radius: 6px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Sidebar */
    .css-1d391kg {
        font-family: 'Inter', sans-serif;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        font-family: 'Inter', sans-serif;
        font-weight: 500;
    }
    
    /* Info boxes */
    .stInfo {
        font-family: 'Roboto', sans-serif;
    }
    
    /* Success messages */
    .stSuccess {
        font-family: 'Roboto', sans-serif;
    }
    
    /* Fixed layout */
    .element-container {
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Page config
st.set_page_config(
    page_title="Text Summarization",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("📝 Text Summarization")
st.markdown("**Summarize law cases, business reports, and general text using BART model**")

# Initialize session state
if 'current_summary' not in st.session_state:
    st.session_state.current_summary = None
if 'extracted_text' not in st.session_state:
    st.session_state.extracted_text = None
if 'current_input_type' not in st.session_state:
    st.session_state.current_input_type = None
if 'just_saved' not in st.session_state:
    st.session_state.just_saved = False
if 'last_input_method' not in st.session_state:
    st.session_state.last_input_method = None

# Sidebar for input options
st.sidebar.header("📋 Input Options")

input_method = st.sidebar.radio(
    "Choose input method:",
    ["Paste Text", "Upload PDF", "Upload Image"],
    help="Select how you want to provide text for summarization",
    key="input_method_radio"
)

# Clear summary when input method changes
if st.session_state.last_input_method != input_method:
    st.session_state.current_summary = None
    st.session_state.current_input_type = None
    st.session_state.just_saved = False
    st.session_state.last_input_method = input_method

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Tips")
st.sidebar.info("""
- First request may take 30-60 seconds to load the model
- Keep text under 5000 characters for faster processing
- PDF and images are processed with OCR/text extraction
""")

# Main content area
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("📥 Input")
    
    text_input = None
    pdf_file = None
    image_file = None
    
    if input_method == "Paste Text":
        text_input = st.text_area(
            "Enter or paste your text:",
            height=350,
            placeholder="Paste your text here... (law cases, business reports, or any text)",
            help="Paste or type the text you want to summarize"
        )
        if text_input:
            char_count = len(text_input)
            st.caption(f"Character count: {char_count}")
    elif input_method == "Upload PDF":
        pdf_file = st.file_uploader(
            "Upload PDF file", 
            type=['pdf'],
            help="Upload a PDF file to extract and summarize text"
        )
        if pdf_file:
            st.success(f"✅ File uploaded: **{pdf_file.name}**")
            st.caption(f"File size: {pdf_file.size / 1024:.2f} KB")
    elif input_method == "Upload Image":
        image_file = st.file_uploader(
            "Upload Image file", 
            type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'],
            help="Upload an image file. Text will be extracted using OCR"
        )
        if image_file:
            st.success(f"✅ File uploaded: **{image_file.name}**")
            st.image(image_file, width=300)
            st.caption(f"File size: {image_file.size / 1024:.2f} KB")

    # Summarize button
    if st.button("🚀 Summarize", type="primary", use_container_width=True):
        if text_input or pdf_file or image_file:
            with st.spinner("⏳ Processing... This may take 10-30 seconds for first request."):
                try:
                    summarizer = get_summarizer()
                    extracted_text = ""
                    input_type = ""
                    
                    if text_input and text_input.strip():
                        extracted_text = text_input.strip()
                        input_type = "text"
                    elif pdf_file:
                        pdf_processor = get_pdf_processor()
                        # Read file content once
                        pdf_content = pdf_file.read()
                        # Reset file pointer if possible (for debugging)
                        pdf_file.seek(0)
                        extracted_text = pdf_processor.extract_text(pdf_content)
                        input_type = "pdf"
                    elif image_file:
                        ocr_service = get_ocr_service()
                        # Read file content once
                        image_content = image_file.read()
                        # Reset file pointer if possible
                        image_file.seek(0)
                        extracted_text = ocr_service.extract_text(image_content)
                        input_type = "image"
                    
                    if extracted_text and extracted_text.strip():
                        # Clear previous summary before generating new one
                        st.session_state.current_summary = None
                        st.session_state.extracted_text = extracted_text  # Store for debugging
                        st.session_state.current_input_type = None
                        
                        summary = summarizer.summarize(extracted_text)
                        st.session_state.current_summary = summary
                        st.session_state.current_input_type = input_type
                        st.session_state.just_saved = False
                        st.rerun()
                    else:
                        st.error("No text could be extracted. Please try again.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
        else:
            st.warning("⚠️ Please provide text, PDF, or image to summarize.")

with col2:
    st.subheader("📄 Summary")
    
    if st.session_state.current_summary:
        st.text_area(
            "Summary:",
            value=st.session_state.current_summary,
            height=350,
            disabled=True,
            key="summary_display"
        )
        
        # Show save status
        if st.session_state.just_saved:
            st.success("✅ Summary saved successfully!")
            st.session_state.just_saved = False
        
        col_save, col_clear = st.columns(2, gap="small")
        with col_save:
            if st.button("💾 Save Summary", use_container_width=True, key="save_btn"):
                try:
                    # Check if already saved in this session
                    if not st.session_state.just_saved and st.session_state.current_summary:
                        storage = get_storage()
                        # Ensure we're saving the current summary and input type
                        summary_to_save = st.session_state.current_summary
                        input_type_to_save = st.session_state.current_input_type
                        
                        summary_id = storage.save_summary(
                            summary=summary_to_save,
                            input_type=input_type_to_save
                        )
                        st.session_state.just_saved = True
                        st.success(f"✅ Summary saved! (Type: {input_type_to_save.upper()})")
                        st.rerun()
                    elif st.session_state.just_saved:
                        st.info("Summary already saved in this session.")
                except Exception as e:
                    st.error(f"❌ Error saving: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
        
        with col_clear:
            if st.button("🗑️ Clear", use_container_width=True, key="clear_btn"):
                st.session_state.current_summary = None
                st.session_state.extracted_text = None  # Clear extracted too
                st.session_state.current_input_type = None
                st.session_state.just_saved = False
                st.rerun()
        
        # Debugging: Show extracted text if it exists
        if st.session_state.extracted_text:
            with st.expander("🔍 View Raw Extracted Text", expanded=False):
                st.info("This is what the model actually sees before summarizing.")
                st.text_area("Extracted Text:", value=st.session_state.extracted_text, height=200, disabled=True)
    else:
        st.info("ℹ️ No summary yet. Enter text, upload PDF, or upload image and click Summarize.")

# Saved Summaries Section
st.divider()
st.header("📚 Saved Summaries")

col_refresh, col_count = st.columns([1, 4])
with col_refresh:
    if st.button("🔄 Refresh", key="refresh_summaries"):
        st.rerun()

def get_summary_title(summary_text, max_length=80):
    """Generate a title from summary text."""
    if not summary_text:
        return "Untitled Summary"
    
    # Remove extra whitespace
    text = summary_text.strip()
    
    # Try to get first sentence
    sentences = text.split('.')
    if len(sentences) > 0 and len(sentences[0]) > 10:
        title = sentences[0].strip()
        if len(title) <= max_length:
            return title + "..." if not title.endswith('.') else title
    
    # If first sentence is too long or doesn't exist, take first N characters
    if len(text) > max_length:
        title = text[:max_length].strip()
        # Try to cut at word boundary
        last_space = title.rfind(' ')
        if last_space > max_length * 0.7:  # If we can cut at a reasonable word boundary
            title = title[:last_space]
        return title + "..."
    
    return text

try:
    storage = get_storage()
    summaries = storage.get_summaries(limit=20)
    
    with col_count:
        if summaries:
            st.caption(f"Total saved: {len(summaries)} summaries")
    
    if summaries:
        for idx, summary in enumerate(summaries, 1):
            # Generate title from summary
            title = get_summary_title(summary.summary)
            date_str = summary.timestamp[:19].replace('T', ' ')
            
            # Create expander with title
            with st.expander(f"📌 {idx}. {title}", expanded=False):
                st.markdown(f"**Type:** {summary.input_type.upper()}")
                st.markdown(f"**Date:** {date_str}")
                st.markdown("---")
                st.markdown("**Summary:**")
                st.markdown(summary.summary)
    else:
        st.info("📭 No saved summaries yet.")
except Exception as e:
    st.error(f"❌ Error loading summaries: {str(e)}")
