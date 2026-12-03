import pymupdf
def extract_pdf_chunks(uploaded_files, chunk_size=1000, overlap=200):
    chunks = []

    for uploaded_file in uploaded_files:
        pdf = pymupdf.open(
            stream=uploaded_file.getvalue(),
            filetype="pdf"
        )

        with pdf:
            for page_index, page in enumerate(pdf):
                text = page.get_text(sort=True).strip()

                if not text:
                    continue

                start = 0

                while start < len(text):
                    end = min(start + chunk_size, len(text))
                    chunk_text = text[start:end]

                    chunks.append({
                        "text": chunk_text,
                        "filename": uploaded_file.name,
                        "page": page_index + 1
                    })

                    if end == len(text):
                        break

                    start = end - overlap

    return chunks
