from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "What is machine learning?",
    "Explain machine learning.",
    "What is photosynthesis?"
]

embeddings = model.encode(sentences)

# Calculate similarity
similarity = cosine_similarity(embeddings)

print("Similarity Scores:\n")

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        print(sentences[i])
        print("AND")
        print(sentences[j])
        print("Similarity:", round(similarity[i][j], 3))
        print()