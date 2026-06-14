import requests

class APIClients:
     
    @staticmethod
    def fetch_book_metadata(title):
        try:
            search_url = "https://openlibrary.org/search.json"
            search_params = {"title": title, "limit": 1}
            search_response = requests.get(search_url, params=search_params, timeout=5).json()
             
            if "docs" in search_response and len(search_response["docs"]) > 0:
                book_doc = search_response["docs"][0]
                book_title = book_doc.get("title", title)
                author = book_doc.get("author_name", ["Невідомий автор"])[0]
                subjects = book_doc.get("subject", [])[:5]
                subject_text = ", ".join(subjects) if subjects else "fiction, cultural narrative, literary merit"
                 
                description = (
                    f"A significant literary work titled '{book_title}' written by {author}. "
                    f"This book explores deep thematic concepts and genres including {subject_text}. "
                    f"It is dynamically indexed in the vector database for advanced semantic context analysis."
                )
                return {
                    "title": f"{author} — {book_title}",
                    "description": description[:500]
                }
        except Exception:
            pass
          
        t_low = title.lower()
        if "sisyphus" in t_low or "сізіф" in t_low:
            description = "A fundamental philosophical essay on absurdism and existential crisis. Deep reflections on the meaning of life, human suffering, hopelessness, and ongoing struggle."
        elif "meaning" in t_low or "сенсу" in t_low:
            description = "A monumental psychological masterpiece focused on logotherapy, surviving deep psychological trauma, concentration camps, and finding profound existential meaning."
        elif "hitchhiker" in t_low or "галактик" in t_low:
            description = "A hilarious cosmic sci-fi comedy adventure. Features space hitchhikers, futuristic dynamic setting, clever satire, and lighthearted galactic humor."
        else:
            description = f"A notable literary work titled '{title}'. Indexed for advanced semantic structure retrieval and context analysis."

        return {
            "title": title,
            "description": description
        }

    @staticmethod
    def fetch_anime_metadata(title):
        try:
            url = f"https://api.jikan.moe/v4/anime?q={title}&limit=1"
            response = requests.get(url, timeout=5).json()
            if "data" in response and len(response["data"]) > 0:
                anime_info = response["data"][0]
                return {
                    "title": anime_info.get("title", title),
                    "description": anime_info.get("synopsis", "Опис аніме відсутній.")[:500]
                }
        except Exception:
            pass

        return {"title": title, "description": f"Анімаційний проєкт: {title}. Неймовірна візуальна естетика та глибока атмосфера всесвіту."}

    @staticmethod
    def fetch_music_metadata(title):
        try:
            url = f"https://itunes.apple.com/search?term={title}&media=music&limit=1"
            response = requests.get(url, timeout=5).json()
             
            if "results" in response and len(response["results"]) > 0:
                track = response["results"][0]
                artist_name = track.get("artistName", "Невідомий виконавець")
                track_title = track.get("trackName", title)
                album_name = track.get("collectionName", "Сингл")
                genre = track.get("primaryGenreName", "Music")
                 
                description = (
                    f"Музична композиція '{track_title}' від виконавця {artist_name}. "
                    f"Альбом: {album_name}. Офіційний трек у жанрі {genre}. "
                    f"Індексується в ШІ-базі для формування атмосфери та контекстного пошуку."
                )
                return {
                    "title": f"{artist_name} — {track_title}",
                    "description": description
                }
        except Exception:
            pass

        return {"title": title, "description": f"Музичний трек '{title}'. Додано користувачем до персональної audio-колекції."}