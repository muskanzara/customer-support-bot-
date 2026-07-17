from sentence_transformers import SentenceTransformer
import chromadb
from knowledgebase import load_documents, chunk_text

# load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# create a persistent client for ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="support_knowledge")

def build_knowledge_base():
    documents = load_documents()
    chunk_id = 0

    for doc in documents:
        chunks = chunk_text(doc["text"])
        for chunk in chunks:
            embedding = model.encode(chunk).tolist()
            collection.add(
                ids=[str(chunk_id)],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{"source": doc["filename"]}]
            )
            chunk_id += 1

    print(f"Total {chunk_id} chunks stored in ChromaDB.")


def search_knowledge_base(query, top_k=3):
    query_embedding = model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    return results["documents"][0]



if __name__ == "__main__":
    build_knowledge_base()