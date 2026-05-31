
import streamlit as st
from pypdf import PdfReader
import re
import math
from collections import Counter


def inject_css():
    st.markdown(
        """
        <style>
        :root {
            color-scheme: light;
            font-family: 'Inter', sans-serif;
        }
        .stApp {
            background: linear-gradient(180deg, #eff6ff 0%, #ffffff 100%);
        }
        .css-1d391kg {
            border-radius: 18px;
        }
        .css-1v3fvcr {
            padding: 1.3rem 1rem;
            border-radius: 22px;
            background: rgba(255, 255, 255, 0.85);
            box-shadow: 0 18px 48px rgba(15, 23, 42, 0.08);
        }
        .stButton>button {
            background-color: #2563eb;
            color: white;
            border-radius: 10px;
            padding: 0.85rem 1rem;
            border: none;
        }
        .stButton>button:hover {
            background-color: #1d4ed8;
        }
        .stTextInput>div>div>input,
        .stTextArea>div>div>textarea {
            border-radius: 12px;
            border: 1px solid #cbd5e1;
            padding: 0.85rem 1rem;
        }
        .stFileUploader {
            border: 1px solid #dbeafe;
            background: rgba(255,255,255,0.92);
            border-radius: 16px;
        }
        .stMarkdown h1,
        .stMarkdown h2 {
            color: #1e3a8a;
        }
        .stMarkdown p,
        .stMarkdown span {
            color: #334155;
        }
        .stDivider>div {
            border-top: 1px solid #e2e8f0;
            margin: 1.4rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "how", "i", "in", "is", "it", "of", "on", "or", "that", "the",
    "this", "to", "was", "were", "what", "when", "where", "which",
    "who", "why", "with", "about", "explain", "tell", "me",
    "do", "does", "did", "can", "could", "would", "should", "pdf",
    "document", "give", "answer", "question", "please", "there",
    "their", "they", "them", "his", "her", "its", "into", "than",
    "then", "also", "have", "has", "had", "not", "you", "your",
}


def clean_words(text):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS and len(word) > 2]


def split_sentences(text):
    clean_text = re.sub(r"\s+", " ", text).strip()
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", clean_text)
        if sentence.strip()
    ]


def chunk_text(text, max_words=130, overlap_sentences=1):
    sentences = split_sentences(text)
    chunks = []
    current_sentences = []
    current_word_count = 0

    for sentence in sentences:
        sentence_word_count = len(clean_words(sentence))

        if current_sentences and current_word_count + sentence_word_count > max_words:
            chunks.append(" ".join(current_sentences))
            current_sentences = current_sentences[-overlap_sentences:]
            current_word_count = sum(len(clean_words(item)) for item in current_sentences)

        current_sentences.append(sentence)
        current_word_count += sentence_word_count

    if current_sentences:
        chunks.append(" ".join(current_sentences))

    return chunks


def make_bigrams(words):
    return {" ".join(pair) for pair in zip(words, words[1:])}


def get_relevant_chunks(text, question, max_chunks=3):
    query_words = clean_words(question)

    if not query_words:
        return []

    chunks = chunk_text(text)
    document_frequency = Counter()

    for chunk in chunks:
        document_frequency.update(set(clean_words(chunk)))

    total_chunks = max(len(chunks), 1)
    query_set = set(query_words)
    query_bigrams = make_bigrams(query_words)
    scored_chunks = []

    for chunk in chunks:
        chunk_words = clean_words(chunk)
        if not chunk_words:
            continue

        chunk_word_set = set(chunk_words)
        matched_words = query_set & chunk_word_set
        coverage = len(matched_words) / len(query_set)

        if coverage < 0.35:
            continue

        chunk_counter = Counter(chunk_words)
        score = 0.0

        for word in matched_words:
            inverse_document_frequency = math.log((1 + total_chunks) / (1 + document_frequency[word])) + 1
            score += chunk_counter[word] * inverse_document_frequency

        chunk_lower = chunk.lower()
        normalized_question = " ".join(query_words)
        if len(query_words) > 1 and normalized_question in chunk_lower:
            score += 4.0

        chunk_bigrams = make_bigrams(chunk_words)
        score += len(query_bigrams & chunk_bigrams) * 2.5
        score += coverage * 3.0

        # Prefer focused chunks over long chunks with a few scattered query words.
        score = score / math.sqrt(len(chunk_words))

        if score >= 0.35:
            scored_chunks.append((score, coverage, chunk))

    scored_chunks.sort(reverse=True, key=lambda item: item[0])
    return [chunk for _, _, chunk in scored_chunks[:max_chunks]]

st.set_page_config(page_title="PDF Q&A", page_icon="📄", layout="centered")
inject_css()

st.title("PDF Question Answer App")

uploaded_file = st.file_uploader(
    "Upload a PDF",
    type="pdf"
)

if uploaded_file is not None:

    pdf = PdfReader(uploaded_file)

    text = ""

    for page in pdf.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n\n"

    text = text.strip()

    if not text:
        st.warning("No readable text was found in this PDF.")
        st.stop()

    st.subheader("PDF Loaded Successfully")

    question = st.text_input(
        "Ask a question about the PDF"
    )

    if question:

        question_lower = question.lower()

        st.subheader("Answer from PDF")

        # Summary Questions
        if "summary" in question_lower or "summarize" in question_lower:

            summary = text[:1000]
            st.write(summary)

        # General Search
        else:

            relevant_chunks = get_relevant_chunks(text, question)

            if relevant_chunks:
                for chunk in relevant_chunks:
                    st.write(chunk)
                    st.divider()
            else:
                st.write("Relevant answer not found in PDF")
