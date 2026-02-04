import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from gtts import gTTS
import io
import time

# Load environment variables
load_dotenv()

# Configure page settings
st.set_page_config(page_title="Talk To Doc", layout="wide", page_icon="📄")

def get_pdf_text(pdf_file):
    """
    Extracts text from the uploaded PDF file.
    """
    text = ""
    try:
        pdf_reader = PdfReader(pdf_file)
        for page in pdf_reader.pages:
            text += page.extract_text()
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None
    return text

def get_text_chunks(text):
    """
    Splits the text into chunks for embedding.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=2000,
        chunk_overlap=200
    )
    chunks = text_splitter.split_text(text)
    return chunks

def get_vector_store(text_chunks):
    """
    Creates a vector store from text chunks using Google Generative AI Embeddings.
    Uses batch processing to avoid rate limits.
    """
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        
        vector_store = None
        batch_size = 20  # Process 20 chunks at a time
        total_chunks = len(text_chunks)
        
        # Create a progress bar
        progress_text = "Creating embeddings (batch processing to avoid rate limits)..."
        my_bar = st.progress(0, text=progress_text)
        
        for i in range(0, total_chunks, batch_size):
            batch = text_chunks[i:i + batch_size]
            
            # Simple retry logic for embeddings
            retry_count = 0
            while retry_count < 3:
                try:
                    if vector_store is None:
                        vector_store = FAISS.from_texts(batch, embedding=embeddings)
                    else:
                        vector_store.add_texts(batch)
                    break # Success, exit retry loop
                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        retry_count += 1
                        time.sleep(2 * retry_count) # Exponential backoff
                    else:
                        raise e # Raise other errors
            
            # Update progress
            progress = min((i + batch_size) / total_chunks, 1.0)
            my_bar.progress(progress, text=f"{progress_text} {int(progress*100)}%")
            
            # Mandatory pause between batches to respect rate limits
            time.sleep(1.0)
            
        my_bar.empty() # Clear progress bar
        return vector_store
    except Exception as e:
        st.error(f"Error creating vector store: {e}")
        return None

def get_answer(docs, user_question):
    """
    Generates answer using Gemini Pro with robust retry logic.
    Handles Text (RAG) inputs.
    """
    
    # PDF RAG MODE
    prompt_template = """
    Answer the question strictly based on the provided context below. If the answer is not in the context, just say "Answer not found in the provided PDF." and do not try to make up an answer.

    Context:
    {context}

    Question: 
    {question}

    Answer:
    """
    
    model = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0.3)
    prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
    
    # Combine context
    context = "\n".join([d.page_content for d in docs]) if docs else ""
    
    chain = prompt | model
    
    # Robust retry logic for Rate Limits (supports "100 questions" use case)
    max_retries = 10 # Increase retries significantly
    for attempt in range(max_retries):
        try:
            response = chain.invoke({"context": context, "question": user_question})
            # Handle response content if it's a list
            if isinstance(response.content, list):
                    for part in response.content:
                        if isinstance(part, dict) and part.get('type') == 'text':
                            return part.get('text')
            return response.content
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                # Calculate wait time: 10s, 20s, 30s...
                wait_time = (attempt + 1) * 5 
                
                # Show a countdown to the user
                placeholder = st.empty()
                for i in range(wait_time, 0, -1):
                    placeholder.warning(f"Rate limit hit. Cooling down... {i}s (Attempt {attempt + 1}/{max_retries})")
                    time.sleep(1)
                placeholder.empty() # Clear warning
                
            else:
                return f"An error occurred: {str(e)}"
    
    return "Error: Google API daily/minute quota exceeded. Please try again in a few minutes."

def text_to_speech(text):
    """
    Converts text to speech using gTTS and returns audio bytes.
    """
    try:
        tts = gTTS(text=text, lang='en')
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        return fp
    except Exception as e:
        st.error(f"TTS Error: {e}")
        return None

def main():
    # --- Custom CSS (Minimal) ---
    st.markdown("""
        <style>
        /* Hide Footer */
        footer {visibility: hidden;}
        
        /* Chat Messages */
        .stChatMessage {
            background-color: #262730;
            border: 1px solid #444;
        }
        </style>
    """, unsafe_allow_html=True)

    # --- Header ---
    st.markdown("<h1 style='text-align: center; margin-bottom: 10px;'>Talk To Doc</h1>", unsafe_allow_html=True)
    st.markdown("""
        <div style='text-align: center; font-size: 1.4rem; color: #B2B2B2; font-weight: 300; margin-bottom: 40px; line-height: 1.6;'>
            Transform your PDF documents into <span style='color: #4DA6FF; font-weight: 600;'>interactive conversations</span>.<br>
            Upload a file and start asking questions instantly.
        </div>
    """, unsafe_allow_html=True)

    # --- Sidebar ---
    with st.sidebar:
        # Initialize session state variables
        if "vector_store" not in st.session_state:
            st.session_state.vector_store = None
            
        # 1. PDF Upload
        pdf_file = st.file_uploader("📄 Upload PDF", type=['pdf'])
        
        if st.button("🚀 Process PDF"):
            if not pdf_file:
                st.warning("Please upload a PDF first!")
            elif not os.getenv("GOOGLE_API_KEY"):
                st.error("Google API Key is missing.")
            else:
                with st.spinner("Processing PDF (Batching enabled)..."):
                    raw_text = get_pdf_text(pdf_file)
                    if raw_text:
                        text_chunks = get_text_chunks(raw_text)
                        vector_store = get_vector_store(text_chunks)
                        if vector_store:
                            st.session_state.vector_store = vector_store
                            st.success("PDF Ready!")

    # --- Chat Logic ---
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            # If audio exists for this message, show it
            if "audio" in message:
                st.audio(message["audio"], format="audio/mp3")

    # Input Area
    prompt = st.chat_input("Ask about your PDF...")
    
    if prompt:
        # User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate Answer
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response_text = ""
                
                if st.session_state.vector_store:
                    # PDF Mode
                    docs = st.session_state.vector_store.similarity_search(prompt, k=5)
                    response_text = get_answer(docs, prompt)
                else:
                    response_text = "Please upload and process a PDF first."
                
                st.markdown(response_text)
                
                # Feature 3: Voice Output
                audio_fp = text_to_speech(response_text)
                if audio_fp:
                    st.audio(audio_fp, format="audio/mp3")
                
                # Save to history
                msg_data = {"role": "assistant", "content": response_text}
                if audio_fp:
                    msg_data["audio"] = audio_fp
                st.session_state.messages.append(msg_data)

    # --- Feature 4: Export Chat ---
    if st.session_state.messages:
        chat_str = ""
        for msg in st.session_state.messages:
            chat_str += f"{msg['role'].upper()}: {msg['content']}\n\n"
        
        st.download_button(
            label="📥 Export Chat History",
            data=chat_str,
            file_name="chat_history.txt",
            mime="text/plain"
        )

    # --- Footer ---
    st.markdown("""
        <div style="position: fixed; left: 0; bottom: 0; width: 100%; background-color: #0E1117; color: #888; text-align: center; padding: 10px; border-top: 1px solid #262730; z-index: 1000;">
            Made with ❤️ by Zuber Khan
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
