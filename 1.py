import os
import tempfile
import easyocr
import streamlit as st
from pdf2image import convert_from_path
from PIL import Image
import torch
from transformers import pipeline
import pandas as pd
import plotly.express as px

# ----------------- CONFIG -----------------
POPPLER_PATH = r"C:\poppler\poppler-25.07.0\Library\bin"  # Change this to your Poppler path

# Load Hugging Face zero-shot classifier
@st.cache_resource
def load_classifier():
    return pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

classifier = load_classifier()

# ----------------- NLP Categorization -----------------
def categorize_text_nlp(text):
    candidate_labels = [
        "Invoice",
        "Resume",
        "Legal Document",
        "Marksheet",
        "Medical Report",
        "Research Paper",
        "Government Form",
        "Letter",
        "Bank Statement",
        "News Article",
        "Technical Manual",
        "Presentation",
        "Handwritten Note",
        "Advertisement",
        "Book",
        "Dataset",
        "Survey Data",
        "Financial Data",
        "Other"
    ]
    result = classifier(text, candidate_labels)
    return result["labels"][0], result

# ----------------- OCR Function -----------------
def process_file(file, langs, use_gpu=True):
    images = []
    ext = os.path.splitext(file.name)[-1].lower()

    # Images
    if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
        images.append(Image.open(file))

    # PDFs
    elif ext == '.pdf':
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file.read())
            tmp.flush()
            images = convert_from_path(tmp.name, poppler_path=POPPLER_PATH)

    # CSVs (special handling)
    elif ext == '.csv':
        df = pd.read_csv(file)

        # Show preview in Streamlit
        st.markdown("### 📊 CSV Preview (first 10 rows)")
        st.dataframe(df.head(10))

        # Summarize dataset
        summary_text = f"This CSV file has {df.shape[0]} rows and {df.shape[1]} columns. "
        summary_text += "The columns are: " + ", ".join(df.columns[:10])  # limit to 10 cols
        preview = df.head(3).to_string(index=False)
        summary_text += " | Sample data: " + preview

        return summary_text

    else:
        st.error(f"Unsupported file type: {ext}")
        return ""

    # Initialize EasyOCR reader
    reader = easyocr.Reader(langs, gpu=use_gpu)

    full_text = []
    for img in images:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            img.save(tmp.name, 'PNG')
            results = reader.readtext(tmp.name)
            full_text.extend([text for _, text, _ in results])

    return " ".join(full_text)

# ----------------- Plotly Chart -----------------
def show_category_chart(result):
    df = pd.DataFrame({
        "Category": result["labels"],
        "Confidence": result["scores"]
    })
    fig = px.bar(
        df,
        x="Category",
        y="Confidence",
        text="Confidence",
        title="📊 Category Prediction Confidence",
        color="Category",
        color_discrete_sequence=px.colors.qualitative.Vivid
    )
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(
        yaxis=dict(range=[0, 1]),
        xaxis_tickangle=-30,
        title_x=0.5,
        title_font=dict(size=20)
    )
    st.plotly_chart(fig, use_container_width=True)

# ----------------- Streamlit UI -----------------
st.set_page_config(page_title="SIH OCR + NLP Dashboard", layout="wide")
st.markdown("<h1 style='text-align: center; color: #4CAF50;'>📄 SIH OCR + NLP Categorization Dashboard</h1>", unsafe_allow_html=True)

# Layout: Sidebar
st.sidebar.header("⚙️ Settings")
lang_options = {
    "English only": ['en'],
    "English + Hindi": ['en', 'hi'],
    "English + Tamil": ['en', 'ta'],   # Tamil must only pair with English
    "English + Bengali": ['en', 'bn']
}
choice = st.sidebar.selectbox("🌐 OCR Language:", list(lang_options.keys()))

# GPU check
gpu_available = torch.cuda.is_available()
if gpu_available:
    st.sidebar.success("GPU detected ✅")
else:
    st.sidebar.warning("No GPU found. Running on CPU.")

uploaded_file = st.sidebar.file_uploader(
    "📂 Upload file", 
    type=["pdf", "png", "jpg", "jpeg", "bmp", "tiff", "csv"]
)

# Main workflow
if uploaded_file is not None:
    with st.spinner("⏳ Processing..."):
        full_text = process_file(uploaded_file, lang_options[choice], use_gpu=gpu_available)

    if full_text.strip():
        col1, col2 = st.columns(2)

        # Show extracted text
        with col1:
            st.markdown("### 📝 Extracted Text / Summary")
            st.text_area("Document Content", full_text, height=350)

        # NLP categorization
        with col2:
            category, result = categorize_text_nlp(full_text)
            st.markdown(f"### 📂 Predicted Category: <span style='color:#2196F3;'>{category}</span>", unsafe_allow_html=True)
            show_category_chart(result)

        # Download button
        st.markdown("### 📥 Export Results")
        st.download_button(
            label="Download Extracted Text",
            data=full_text,
            file_name=f"{os.path.splitext(uploaded_file.name)[0]}_OCR.txt",
            mime="text/plain"
        )

        st.success("✅ OCR + NLP Completed Successfully!")
