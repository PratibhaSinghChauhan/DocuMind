
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

from pdf_processor import extract_text_from_pdf, create_chunks


# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def create_vector_store(pdf_path):

    # Extract text from PDF
    pages = extract_text_from_pdf(pdf_path)

    # Create chunks
    chunks = create_chunks(pages)

    # Extract text from chunks
    texts = [chunk["text"] for chunk in chunks]

    # Generate embeddings
    embeddings = model.encode(texts)

    # Convert embeddings into float32 NumPy array
    embeddings = np.array(embeddings).astype("float32")

    print("Embeddings generated:", len(embeddings))

    # Create FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)

    # Store embeddings
    index.add(embeddings)

    print("Total vectors stored:", index.ntotal)

    return index, chunks


def search_pdf(query, index, chunks, top_k=3):

    # Generate query embedding
    query_embedding = model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")

    # Search FAISS
    distances, indices = index.search(query_embedding, top_k)

    results = []

    for i in range(len(indices[0])):

        chunk_index = indices[0][i]

        if chunk_index == -1:
            continue

        results.append({
            "page": chunks[chunk_index]["page"],
            "text": chunks[chunk_index]["text"],
            "distance": float(distances[0][i])
        })

    return results


# Test the functions
if __name__ == "__main__":

    index, chunks = create_vector_store("sample.pdf")

    results = search_pdf(
        "What is double integration?",
        index,
        chunks
    )

    for result in results:
        print("\nPage:", result["page"])
        print("Text:", result["text"])
