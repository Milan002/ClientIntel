# 🤖 RAG Chatbot with Google Gemini

A Retrieval-Augmented Generation (RAG) system built with **FastAPI**, **Streamlit**, and **Google Gemini**. This application allows users to upload PDF documents and ask questions about their content using advanced vector search and generative AI.

## 🚀 Features

*   **PDF Ingestion**: Upload and process PDF documents instantly.
*   **Vector Embeddings**: Uses Google's `embedding-001` model to create semantic vector representations of text.
*   **Vector Database**: Stores embeddings locally using **ChromaDB** for fast retrieval.
*   **Generative QA**: Uses **Gemini Pro** to generate accurate answers based on the retrieved context.
*   **Clean UI**: User-friendly interface built with **Streamlit**.
*   **Robust Backend**: High-performance API built with **FastAPI**.

## 🛠️ Tech Stack

*   **Language**: Python 3.10+
*   **Backend**: FastAPI, Uvicorn
*   **Frontend**: Streamlit
*   **AI/LLM**: LangChain, Google Gemini (via `langchain-google-genai`)
*   **Database**: ChromaDB (Local Vector Store)

## 📋 Prerequisites

*   Python 3.10 or higher
*   A Google Cloud API Key with access to Gemini API. [Get it here](https://aistudio.google.com/app/apikey).

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/rag-gemini-chatbot.git
    cd rag-gemini-chatbot
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up Environment Variables:**
    Create a `.env` file in the root directory and add your Google API Key:
    ```env
    GOOGLE_API_KEY=your_actual_api_key_here
    ```

## 🏃‍♂️ Usage

### 1. Start the Backend Server
Open a terminal and run:
```bash
python backend.py
# The server will start at http://localhost:8000
```

### 2. Start the Frontend Application
Open a **new** terminal and run:
```bash
streamlit run frontend.py
# The app will open in your browser at http://localhost:8501
```

### 3. Use the App
1.  Go to the **Sidebar** and upload a PDF file.
2.  Click **"Process PDF"** to generate embeddings.
3.  Type your question in the chat input and get answers based on your document!

## 📂 Project Structure

```
├── backend.py          # FastAPI application (API endpoints & RAG logic)
├── frontend.py         # Streamlit application (UI)
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (API Keys)
└── README.md           # Project documentation
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

---
*Built with ❤️ using LangChain & Gemini*
