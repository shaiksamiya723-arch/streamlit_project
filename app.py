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

        question_lower = question.lower()

        st.subheader("Answer from PDF")

        # Summary Questions
        if "summary" in question_lower:

            summary = text[:1000]
            st.write(summary)

        # General Search
        else:

            lines = text.split(".")

            found = False

            for line in lines:

                for word in question_lower.split():

                    if word in line.lower():

                        st.write(line.strip())

                        found = True
                        break

                if found:
                    break

            if not found:
                st.write("Relevant answer not found in PDF")
