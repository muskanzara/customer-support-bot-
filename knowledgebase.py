import os

def load_docouments(data_folder= "data"):
    docouments = []
    for filename in os.listdir(data_folder):
        if filename.endswith(".txt"):
            filepath = os.path.join(data_folder, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read() 
                docouments.append({"filename": filename, "text": text})
    return docouments

def chunk_text(text, chunk_size=300):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks

#Test the functions
if __name__ == "__main__":
    documents = load_docouments()
    print(f"Total file loaded : {len(documents)}")
    for doc in documents:
        chunks = chunk_text(doc["text"])
        print(f"{doc['filename']} has {len(chunks)}chunks.")