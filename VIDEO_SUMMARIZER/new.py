import openai

client = openai.OpenAI(
    api_key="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",  # replace with your working key
    base_url="https://openrouter.ai/api/v1"
)

def ask_question(paragraph, question):
    messages = [
        {"role": "system", "content": "You are CodeMentorGPT, a helpful coding mentor."},
        {"role": "user", "content": f"Use ONLY the following paragraph to answer questions:\n\n{paragraph}"},
        {"role": "user", "content": f"Question: {question}"}
    ]

    response = client.chat.completions.create(
        model="mistralai/mixtral-8x7b-instruct",
        messages=messages,
        temperature=0.7
    )
    return response.choices[0].message.content

def main():
    # 🔗 Your CodeWhisper paragraph
    paragraph = """Introducing CodeWhisper – Your Intelligent GitHub Repository Companion

A few weeks ago, I finally got my own personal laptop. It was a moment I had been waiting for — my own machine, my own space to build, learn, and create. And with that excitement, I told myself:

“Let the first project on this laptop be something truly special — not just another typical app, but something I’ll remember and be proud of.”
So I began exploring ideas in NLP, one of my favorite fields. I came across several GitHub summarizer tools. Most of them were quite basic — they extracted a summary solely from the README.md file. While that was helpful, it didn’t feel complete.

That’s when the idea hit me:
Why not build a tool that dives deeper — one that analyzes the entire repository, not just the README?
And that’s how CodeWhisper was born.
🧠 What is CodeWhisper?
CodeWhisper is an NLP-powered tool that intelligently analyzes and summarizes GitHub repositories — even if they don’t have a README. Instead of relying on just one file, it pulls content from various sources inside the repo:
✅ .py files — Extracts classes, functions, and docstrings
✅ requirements.txt — Lists dependencies
✅ .md and .txt files — Parses developer notes and guides
✅ .html files — Highlights any UI structure
✅ And yes, the README.md too — if it's available

All of this is then summarized using state-of-the-art NLP models from Hugging Face, like facebook/bart-large-cnn, ensuring the output is concise, meaningful, and insightful.

💡 Why this project matters to me
This isn’t just a tool I built — it’s a symbolic first. The first creation from a laptop that I waited for. A reminder that every project can be more than just code — it can carry a story, a beginning, and a vision.

CodeWhisper taught me:
How to integrate multiple file types and contexts into one NLP stream
How to go beyond the README and build something genuinely helpful
That even small ideas can become impactful when thought through deeply
🔗 I'm incredibly excited to continue improving it, maybe even add features like repo search, contribution suggestions, or AI-generated READMEs in the future!

📌 CodeWhisper isn’t just a tool. It’s a developer’s assistant, a learning guide, and for me — a memory.
"""
    while True:
        question = input("\nAsk a question about the paragraph (or type 'exit'): ")
        if question.lower() == "exit":
            break
        answer = ask_question(paragraph, question)
        print("\nAnswer:", answer)

if __name__ == "__main__":
    main()