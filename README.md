# Talk To Doc - AI PDF Assistant

Talk To Doc is a powerful RAG (Retrieval-Augmented Generation) application that allows you to chat with your PDF documents and Images. Built with Streamlit, LangChain, and Google Gemini AI, it offers instant answers, voice output, and multi-modal support.

## 🌟 Features

*   **📄 Chat with PDFs**: Upload any PDF and ask questions about its content.
*   **🖼️ Multi-Modal Support**: Upload images (charts, diagrams, photos) and ask the AI to describe or analyze them.
*   **🔊 Voice Output**: Listen to the AI's answers with built-in Text-to-Speech (TTS).
*   **💾 Export Chat**: Download your entire conversation history as a text file.
*   **🎨 High Contrast Dark Theme**: A sleek, accessible UI designed for focus.
*   **⚡ Smart Rate Limiting**: Automatically handles API rate limits with a smart retry system and countdown timer.

## 🛠️ Tech Stack

*   **Frontend**: Streamlit
*   **LLM**: Google Gemini (via `langchain-google-genai`)
*   **Embeddings**: Google Generative AI Embeddings
*   **Vector Store**: FAISS (Local, In-Memory)
*   **PDF Processing**: pypdf
*   **Text-to-Speech**: gTTS

## 🚀 Quick Start

### Prerequisites

*   Python 3.10 or higher
*   A Google Cloud API Key (Get it from [Google AI Studio](https://aistudio.google.com/))

### Installation

1.  **Clone the repository** (or download the files):
    ```bash
    git clone <repository-url>
    cd demo_RAG
    ```

2.  **Create a Virtual Environment** (Recommended):
    ```bash
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # Mac/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up API Key**:
    *   Open the `.env` file.
    *   Add your Google API Key:
        ```env
        GOOGLE_API_KEY=your_actual_api_key_here
        ```

### Running the App

Double-click `run.bat` (Windows) or run the command:

```bash
streamlit run app.py
```

## 💡 How to Use

1.  **Upload**: Use the sidebar to upload a PDF document or an Image.
2.  **Process**: Click "🚀 Process PDF" for documents. Images are processed instantly.
3.  **Chat**: Type your question in the chat box.
4.  **Listen**: Click the audio player to hear the answer.
5.  **Export**: Click "📥 Export Chat History" to save your conversation.

## ⚠️ Note on Rate Limits

This app uses the free tier of Google Gemini API. If you ask too many questions too quickly, you might hit a "Rate Limit". The app includes a smart cooldown system that will automatically wait and retry for you. Just sit tight!

## 📜 License

This project is open-source and available for educational purposes.
