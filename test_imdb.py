from imdb import Cinemagoer

ia = Cinemagoer()

def test_search(title):
    print(f"Searching for: {title}")
    try:
        results = ia.search_movie(title)
        if results:
            movie = results[0]
            print(f"Found: {movie['title']} (ID: {movie.movieID})")
            try:
                ia.update(movie)
                print(f"Cover URL: {movie.get('cover url')}")
                print(f"Rating: {movie.get('rating')}")
            except Exception as e:
                print(f"Update failed: {e}")
        else:
            print("No results found.")
    except Exception as e:
        print(f"Search failed: {e}")

test_search("The Matrix")

print("\nDirect Fetch Test:")
try:
    movie = ia.get_movie('0133093') # The Matrix
    print(f"Direct Fetch: {movie['title']}")
except Exception as e:
    print(f"Direct Fetch Failed: {e}")
