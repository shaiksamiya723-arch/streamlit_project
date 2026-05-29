import streamlit as st
from pypdf import PdfReader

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
            text += page_text

    st.subheader("PDF Loaded Successfully")

    question = st.text_input(
        "Ask a question about the PDF"
    )

    if question:

        question = question.lower()

        # Summary feature
        if "summary" in question:
            summary = text[:500]
            st.subheader("Answer from PDF")
            st.write(summary)

        # What is feature
        elif "what is" in question:

            words = question.split()

            if len(words) > 2:
                keyword = words[-1]

                lines = text.split(".")

                answer_found = False

                for line in lines:

                    if keyword.lower() in line.lower():
                        st.subheader("Answer from PDF")
                        st.write(line)
                        answer_found = True
                        break

                if not answer_found:
                    st.write("Answer not found in PDF")

        else:
            st.subheader("Answer from PDF")
            st.write("Question received. More RAG features coming soon.")
