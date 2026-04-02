import streamlit as st
import whisper
import subprocess
import matplotlib.pyplot as plt
import networkx as nx
import nltk
from nltk.tokenize import sent_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import textwrap
import openai

# -------------------------
# NLTK Setup
# -------------------------
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)  # Fix for new NLTK versions

# -------------------------
# OpenAI Client (via OpenRouter)
# -------------------------
client = openai.OpenAI(
    api_key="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",   # 🔑 replace with your actual key
    base_url="https://openrouter.ai/api/v1"
)

def ask_question(paragraph, question):
    messages = [
        {"role": "system", "content": "You are Project MentorGPT, a helpful developer assisting mentor."},
        {"role": "user", "content": f"Use ONLY the following paragraph to answer questions:\n\n{paragraph}"},
        {"role": "user", "content": f"Question: {question}"}
    ]

    response = client.chat.completions.create(
        model="mistralai/mixtral-8x7b-instruct",
        messages=messages,
        temperature=0.7
    )
    return response.choices[0].message.content

# -------------------------
# 1. Extract audio with FFmpeg
# -------------------------
def extract_audio(video_path, audio_path="extracted_audio.wav"):
    command = [
        "ffmpeg", "-i", video_path,
        "-vn",                   # strip video
        "-acodec", "pcm_s16le",  # WAV format
        "-ar", "16000",          # 16kHz
        "-ac", "1",              # mono
        audio_path, "-y"
    ]
    subprocess.run(command, check=True)
    return audio_path

# -------------------------
# 2. Transcription using Whisper
# -------------------------
@st.cache_data(show_spinner="📝 Transcribing with Whisper...")
def transcribe_audio(audio_path):
    model = whisper.load_model("base")  # or "small", "medium" for better accuracy
    result = model.transcribe(audio_path)
    return result["text"]

# -------------------------
# 3. Summarization (TextRank)
# -------------------------
@st.cache_data
def summarize_transcript(transcript, top_n=8):
    sentences = sent_tokenize(transcript)
    if len(sentences) <= top_n:
        return sentences

    # Vectorize sentences
    vectorizer = TfidfVectorizer(stop_words="english")
    X = vectorizer.fit_transform(sentences)

    # Build similarity graph
    sim_matrix = cosine_similarity(X)
    np.fill_diagonal(sim_matrix, 0)

    # Apply TextRank (PageRank on similarity graph)
    nx_graph = nx.from_numpy_array(sim_matrix)
    scores = nx.pagerank(nx_graph)

    # Rank sentences
    ranked = sorted(((scores[i], s) for i, s in enumerate(sentences)), reverse=True)
    top_sentences = [s for _, s in ranked[:top_n]]

    return top_sentences

# -------------------------
# 4. Flowchart Generation
# -------------------------
def generate_generic_flowchart(transcript):
    steps = summarize_transcript(transcript)

    # Create flow graph
    G = nx.DiGraph()
    for i in range(len(steps) - 1):
        G.add_edge(f"Step {i+1}: " + steps[i], f"Step {i+2}: " + steps[i+1])

    # Wrap text
    labels = {n: "\n".join(textwrap.wrap(n, width=40)) for n in G.nodes()}

    # Layout (hierarchical if Graphviz available, else spring layout)
    try:
        pos = nx.nx_pydot.graphviz_layout(G, prog="dot")
    except:
        pos = nx.spring_layout(G, seed=42)

    # Draw flowchart
    plt.figure(figsize=(12, 8))
    nx.draw(G, pos, labels=labels, with_labels=True,
            node_size=6000, node_color="skyblue",
            font_size=9, font_weight="bold",
            arrows=True, arrowstyle="->", arrowsize=15)

    plt.savefig("flowchart.png", bbox_inches="tight")
    plt.close()
    return "flowchart.png"

# -------------------------
# 5. Streamlit UI
# -------------------------
def main():
    st.title("🎥 Project Video Flowchart + Q&A Generator")

    uploaded_file = st.file_uploader("Upload a project explanation video", type=["mp4", "mov", "avi", "mkv"])
    if uploaded_file is not None:
         # ✅ Streamlit will handle permissions and playback
        st.video(uploaded_file)
        video_path = "uploaded_video.mp4"
    # Optional: save locally if you need to process it
        with open("uploaded_video.mp4", "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("Video saved as uploaded_video.mp4")

        

        # Step 1: Extract audio
        st.info("🔊 Extracting audio...")
        audio_path = extract_audio(video_path)

        # Step 2: Transcribe
        st.info("📝 Transcribing with Whisper...")
        transcript = transcribe_audio(audio_path)
        st.subheader("Transcript")
        st.write(transcript)

        # Step 3: Flowchart
        st.info("📊 Generating flowchart (summarized)...")
        flowchart_path = generate_generic_flowchart(transcript)
        st.subheader("Flowchart")
        st.image(flowchart_path, use_container_width=True)

        # Step 4: Q&A Section
        st.subheader("💬 Ask Questions about the Project/Idea")
        # Initialize session state for storing Q&A
        if "qa_history" not in st.session_state:
            st.session_state.qa_history = []
        level = st.radio("Choose answer style:", ["Beginner", "Advanced"], horizontal=True)
        user_question = st.text_input("Enter your question:")
        if st.button("🗑️ Clear History"):
            st.session_state.qa_history = []
            st.success("Q&A history cleared!")

        if user_question:
            with st.spinner("Thinking..."):
                context_question = f"Answer at a {level} level. Question: {user_question}"
                answer = ask_question(transcript, user_question)

    # Save Q&A to session history
            st.session_state.qa_history.append({"q": user_question, "a": answer,
        "level": level})

# Display Q&A history
        if st.session_state.qa_history:
            st.markdown("### 📝")
            for idx, qa in enumerate(st.session_state.qa_history, 1):
                st.markdown(f"**Q{idx}:** {qa['q']}")
                st.markdown(f"**A{idx}:** {qa['a']}")
                st.markdown("---")

if __name__ == "__main__":
    main()
