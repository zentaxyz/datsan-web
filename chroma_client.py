import chromadb

CHROMA_PATH = r"C:\ChromaDB\RAG\database\chroma"
client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(name="quanlydatsan_knowledge")
