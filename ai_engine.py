import os
import chromadb
from sentence_transformers import SentenceTransformer
import random

class AIEngine:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        db_path = os.path.join(os.path.dirname(__file__), "chroma_db")
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(name="user_media_library")

    def add_media_to_db(self, user_id, media_id, title, description, category):
        doc_id = f"{user_id}_{category}_{media_id}"
        embedding = self.model.encode(description).tolist()
         
        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[description],
            metadatas=[{
                "user_id": int(user_id),
                "title": title,
                "category": category,
                "status": "В процесі"
            }]
        )
        return doc_id

    def update_media_status(self, user_id, category, media_id, new_status):
        doc_id = f"{user_id}_{category}_{media_id}"
        try:
            existing = self.collection.get(ids=[doc_id])
            if existing and existing['metadatas']:
                meta = existing['metadatas'][0]
                doc_text = existing['documents'][0]
                
                meta["status"] = new_status
                
                self.collection.update(
                    ids=[doc_id],
                    documents=[doc_text],
                    metadatas=[meta]
                )
                return True
            return False
        except Exception:
            return False

    def search_by_vibe(self, user_id, query_text, limit=10):
        q_low = query_text.lower()
         
        target_category = None
        if any(w in q_low for w in ["рок", "музика", "пісня", "трек", "rock", "music", "song", "track"]):
            target_category = "music"
        elif any(w in q_low for w in ["книга", "почитати", "роман", "book", "read", "author"]):
            target_category = "books"
        elif any(w in q_low for w in ["аніме", "мульт", "серіал", "anime", "watch", "show"]):
            target_category = "anime"
         
        results = self.collection.get(
            where={"user_id": int(user_id)}
        )
         
        all_candidates = []
        if results and results['metadatas']:
            for i in range(len(results['metadatas'])):
                metadata = results['metadatas'][i]
                category = metadata.get("category", "unknown")               
                 
                if not target_category or category == target_category:
                    all_candidates.append({
                        "title": metadata.get("title", "Без назви"),
                        "category": category,
                        "status": metadata.get("status", "В процесі")
                    })         
         
        if all_candidates:
            return [random.choice(all_candidates)]
             
        return []