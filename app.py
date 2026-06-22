import fitz
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import google.generativeai as genai

# -----------------------------
# GEMINI API KEY
# -----------------------------
genai.configure(api_key="your_gemini_api_key_here")

# -----------------------------
# READ PDF
# -----------------------------
pdf = fitz.open("docs/sample.pdf")

text = ""

for page in pdf:
    text += page.get_text()

pdf.close()

# -----------------------------
# CHUNKING
# -----------------------------
chunk_size = 500
chunks = []

for i in range(0, len(text), chunk_size):
    chunks.append(text[i:i + chunk_size])

# -----------------------------
# EMBEDDING MODEL
# -----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")

embeddings = model.encode(chunks)

# -----------------------------
# USER QUESTION
# -----------------------------
query = input("Ask a question: ")

query_embedding = model.encode([query])

# -----------------------------
# SIMILARITY SEARCH
# -----------------------------
scores = cosine_similarity(query_embedding, embeddings)

best_index = scores.argmax()

context = chunks[best_index]

print("\nRetrieved Context:\n")
print(context)

# -----------------------------
# GEMINI MODEL
# -----------------------------
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

prompt = f"""
You are a helpful assistant.

Answer the question using ONLY the provided context.

Context:
{context}

Question:
{query}
"""

response = gemini_model.generate_content(prompt)

print("\nAnswer:")
print(response.text)