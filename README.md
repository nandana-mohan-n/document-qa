# Document Q&A — AI-Powered PDF Assistant

A document question-answering website built for the Kuroshio AI Product Engineer Internship assignment. Users can upload multiple PDFs and ask questions, receive document-grounded answers with file and page citations, and view their chat history.

**Live application:** https://document-question-answer-ai.streamlit.app

## Features

- Upload up to three PDFs simultaneously.
- Interactive chat interface and session-based chat history.
- Retrieval-Augmented Generation (RAG) using uploaded documents.
- Source citations with the original filename and page number.
- Explicit fallback when requested information is unavailable.
- Secure API configuration through environment variables.
- Live deployment on Streamlit Community Cloud (bonus).

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Web interface and session state |
| PyMuPDF | Page-wise PDF text extraction |
| scikit-learn | TF-IDF retrieval and cosine similarity |
| Google Gemini 3.5 Flash-Lite | Answer generation |
| python-dotenv | Local environment configuration |
| GitHub | Version control |
| Streamlit Community Cloud | Deployment |

## How It Works

1. Upload PDFs and click **Process Documents**.
2. Extract text from each page and divide it into chunks with source metadata.
3. Build a TF-IDF index of the chunks.
4. Convert the user's question into a TF-IDF vector and rank chunks using cosine similarity.
5. Send up to five relevant chunks to Gemini with instructions to answer only from the supplied context.
6. Parse the structured JSON response and map valid source IDs back to the original filename and page number.
7. Display the answer and citations, or a clear unavailable-information message.

## How I split the PDFs

I used page-wise character-based chunking with a maximum chunk size of **1,000 characters** and an overlap of **200 characters**. Text is extracted using PyMuPDF with sorted reading order. Empty pages are skipped, and chunks never cross page boundaries.

For longer pages, the next chunk begins 800 characters after the previous chunk's start. The overlap preserves context near chunk boundaries and reduces the risk of separating related information. Short pages remain a single chunk. Character-based splitting is lightweight and easy to implement for this assignment, although it can split words or sentences.

Each chunk stores three fields:

- `text`: the extracted text segment.
- `filename`: the original uploaded PDF filename.
- `page`: the one-based page number (`page_index + 1`).

The page-wise approach preserves accurate source locations. The model returns chunk IDs rather than inventing filenames or page numbers, and the application maps these IDs to the stored metadata.

## Handling Missing Information

The model is instructed to use only retrieved document content, avoid assumptions, distinguish dates and quarters, and return a structured response indicating whether the answer is found. If no relevant chunks are retrieved, the model reports that information is missing, or no valid source IDs are returned, the application displays:

> This information is not available in the uploaded documents.

API failures are handled separately from missing information. These safeguards reduce hallucinations but do not guarantee that every generated answer is correct.

## Project Structure

```text
document-qa/
├── app.py
├── pdf_processor.py
├── rag_engine.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── screenshots/
    ├── q1.png
    ├── q2.png
    ├── q3.png
    ├── q4.png
    └── q5.png
```

## Assignment Test Questions

Test documents: `Kuroshio_Test_Energy_Report_Q3_2026.pdf` and `Kuroshio_Test_Maintenance_Log_2026.pdf`, uploaded together.

### 1. What was the total energy consumption of the building in Q3 2026?

Expected: **1,248,600 kWh**. Source: Energy Report, page 1.

![Question 1](screenshots/q1.png)

### 2. Which system used the most energy, and what was its share?

Expected: **HVAC, 58%**. Source: Energy Report, page 2.

![Question 2](screenshots/q2.png)

### 3. When was Chiller 2 serviced?

Expected: **22 August 2026**. Source: Maintenance Log, page 1.

![Question 3](screenshots/q3.png)

### 4. What is the capacity of the building's solar panels?

Expected: Information unavailable in the uploaded documents.

![Question 4](screenshots/q4.png)

### 5. What was the total energy cost for Q4 2026?

Expected: Information unavailable in the uploaded documents.

![Question 5](screenshots/q5.png)

## Deployment

The application is deployed on Streamlit Community Cloud from the GitHub `main` branch, using `app.py` as the entry point. The Gemini API key is configured through Streamlit Secrets rather than stored in the repository.

## AI Tools Used

- **ChatGPT:** Assisted with architecture selection, code debugging and README preparation.
- **Google Gemini:** Used as the application's runtime language model to generate answers from retrieved document context.

## Limitations

- Supports text-based PDFs; scanned documents requiring OCR are not supported.
- Chat history is session-based and is not stored in a persistent database.
- TF-IDF relies on lexical similarity and may miss some paraphrased questions.
- Retrieved text is sent to Gemini for answer generation; avoid uploading sensitive documents.
- Answer generation depends on Gemini API availability and quota.
