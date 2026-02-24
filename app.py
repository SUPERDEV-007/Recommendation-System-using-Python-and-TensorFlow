from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from models.hybrid_model import HybridRecommender
from textblob import TextBlob
from imdb import Cinemagoer
import os
import pandas as pd
import random

app = Flask(__name__)
app.secret_key = 'supersecretkey' # For session management

# Initialize Hybrid Recommender
# This will now load saved weights instantly if train.py was run
recommender = HybridRecommender()
recommender.initialize()

# Initialize IMDb
ia = Cinemagoer()
imdb_cache = {}

@app.route('/')
def home():
    # Check if user has completed onboarding
    if not session.get('onboarded'):
        return redirect(url_for('onboarding'))
    return render_template('index.html')

@app.route('/onboarding')
def onboarding():
    # Get unique languages and types for the dropdowns
    df = recommender.content_model.df
    languages = sorted(df['Language Indicator'].unique().tolist())
    content_types = sorted(df['Content Type'].unique().tolist())
    return render_template('onboarding.html', languages=languages, content_types=content_types)

@app.route('/api/onboard', methods=['POST'])
def api_onboard():
    data = request.json
    selected_languages = data.get('languages', [])
    selected_types = data.get('content_types', [])
    
    # Store preferences in session
    session['preferences'] = {
        'languages': selected_languages,
        'types': selected_types
    }
    session['onboarded'] = True
    
    return jsonify({'status': 'success'})

@app.route('/api/get_metadata', methods=['GET'])
def get_metadata():
    title = request.args.get('title')
    if not title:
        return jsonify({'error': 'Title required'}), 400
        
    if title in imdb_cache:
        return jsonify(imdb_cache[title])
        
    try:
        # Search for the movie
        results = ia.search_movie(title)
        if not results:
            return jsonify({'error': 'Not found'}), 404
            
        # Get the first result
        movie = results[0]
        ia.update(movie) # Fetch full details
        
        metadata = {
            'poster': movie.get('cover url'),
            'rating': movie.get('rating'),
            'imdb_id': movie.movieID,
            'plot': movie.get('plot outline')
        }
        
        # Clean up large image URL if needed (IMDb sometimes returns huge ones)
        if metadata['poster']:
             # Use the resized version if available or original
             pass

        imdb_cache[title] = metadata
        return jsonify(metadata)
    except Exception as e:
        print(f"IMDb Error for {title}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json
    title = data.get('title', '')
    
    # If no title provided, use preferences (Cold Start / Feed)
    if not title:
        prefs = session.get('preferences', {})
        pref_langs = prefs.get('languages', [])
        pref_types = prefs.get('types', [])
        
        df = recommender.content_model.df
        
        # Filter by preferences
        filtered_df = df.copy()
        if pref_langs:
            filtered_df = filtered_df[filtered_df['Language Indicator'].isin(pref_langs)]
        if pref_types:
            filtered_df = filtered_df[filtered_df['Content Type'].isin(pref_types)]
            
        # If filter is too strict, relax it
        if filtered_df.empty:
            filtered_df = df
            
        # Sort by popularity (Hours Viewed) and pick random top items
        top_items = filtered_df.sort_values('Hours Viewed', ascending=False).head(50)
        recommendations = top_items.sample(min(10, len(top_items))).to_dict('records')
        
    else:
        # Normal Recommendation (Hybrid)
        recommendations = recommender.recommend(user_id=None, title=title)
        
        # Fallback: If local search fails, check IMDb
        if not recommendations:
            try:
                # Search IMDb
                results = ia.search_movie(title)
                if results:
                    movie = results[0]
                    ia.update(movie)
                    
                    # Determine type (Movie/Show) mappings
                    kind = movie.get('kind', 'movie')
                    content_type = 'Movie' if kind in ['movie', 'tv movie'] else 'Show'
                    
                    found_item = {
                        'Title': movie.get('title'),
                        'Content Type': content_type,
                        'Language Indicator': 'English', # Assumption/Fallback
                        'Rating': movie.get('rating', 0.0),
                        'Hours Viewed': 'N/A', # Not in our DB
                        'IMDb_Link': f"https://www.imdb.com/title/tt{movie.movieID}/",
                        'is_external': True # Flag for UI if needed
                    }
                    
                    # Get similar items from our DB based on Type
                    df = recommender.content_model.df
                    similar_items = df[df['Content Type'] == content_type].sort_values('Hours Viewed', ascending=False).head(50)
                    similar_recs = similar_items.sample(min(9, len(similar_items))).to_dict('records')
                    
                    recommendations = [found_item] + similar_recs
            except Exception as e:
                print(f"IMDb Fallback Error: {e}")
    
    if not recommendations:
        return jsonify({'error': 'Title not found or no recommendations available'}), 404
    
    # Enrich with Metadata (Real timestamps or N/A, no fake ratings)
    for item in recommendations:
        if 'Rating' not in item or item['Rating'] == 0.0:
            item['Rating'] = 'N/A' # Wait for real data
        
        # Keep IMDb Link as it's useful fallback
        if 'IMDb_Link' not in item:
            item['IMDb_Link'] = f"https://www.imdb.com/find?q={item['Title'].replace(' ', '+')}"

    return jsonify({'recommendations': recommendations})

@app.route('/dashboard')
def dashboard():
    # Analytics Data
    content_df = recommender.content_model.df
    genre_counts = content_df['Content Type'].value_counts().to_dict() # Using Type as Genre proxy
    
    interactions_df = recommender.collab_model.df
    top_users = interactions_df['User_ID'].value_counts().head(5).to_dict()
    
    lang_counts = content_df['Language Indicator'].value_counts().to_dict()
    
    return render_template('dashboard.html', 
                           genre_counts=genre_counts, 
                           top_users=top_users, 
                           lang_counts=lang_counts)

@app.route('/chat', methods=['POST'])
def chat():
    from thefuzz import process
    user_message = request.json.get('message', '').strip()
    user_message_lower = user_message.lower()
    
    response_text = ""
    card_data = None
    
    # 1. Greetings & Help (Exact words)
    user_words = set(user_message_lower.split())
    if any(x in user_words for x in ['hello', 'hi', 'hey']):
        return jsonify({'response': "Hello! I'm PopcornBot 🍿. I can help you find movies. Try typing a genre like 'Horror' or a movie title!"})
    
    if 'help' in user_message_lower:
        return jsonify({'response': "Try: 'Recommend Horror movies', 'Movies like Inception', or just type 'Wednesday'."})

    # 2. Check for Genres (Fuzzy Match for precision)
    genres = ['action', 'adventure', 'animation', 'biography', 'comedy', 'crime', 'documentary', 'drama', 'family', 'fantasy', 'film-noir', 'history', 'horror', 'music', 'musical', 'mystery', 'romance', 'sci-fi', 'short', 'sport', 'thriller', 'war', 'western']
    
    best_genre_match = process.extractOne(user_message_lower, genres)
    
    if best_genre_match and best_genre_match[1] > 90:
        found_genre = best_genre_match[0]
        # Verify it's not just a substring of a common word
        if len(user_message_lower) < 50:
            try:
                # Use IMDb to find a movie of this genre
                results = ia.search_movie(f"{found_genre} movie")
                if results:
                    movie = results[0]
                    # Try to fetch full details, but fail gracefully
                    try: ia.update(movie)
                    except: pass
                    
                    response_text = f"For <b>{found_genre.capitalize()}</b>, you should check out '<b>{movie.get('title')}</b>'!"
                    card_data = {
                        'title': movie.get('title'),
                        'poster': movie.get('cover url', 'https://placehold.co/300x450?text=No+Poster'),
                        'rating': movie.get('rating', 'N/A'),
                        'imdb_link': f"https://www.imdb.com/title/tt{movie.movieID}/"
                    }
                    return jsonify({'response': response_text, 'card': card_data})
            except:
                pass # Fall through

    # 3. Specific "Like" Command
    if 'like' in user_words and ('recommend' in user_words or 'suggest' in user_words):
         parts = user_message_lower.split('like')
         if len(parts) > 1:
             query = parts[1].strip()
             recs = recommender.recommend(user_id=None, title=query)
             if recs:
                 rec = recs[0]
                 response_text = f"If you liked '{query}', try '<b>{rec['Title']}</b>'!"
                 
                 # Prepare Fallback Card Data
                 encoded_title = rec['Title'].replace(' ', '%20')
                 seed = encoded_title.replace('%20', '')
                 card_data = {
                     'title': rec['Title'],
                     'poster': f"https://picsum.photos/seed/{seed}/300/450",
                     'rating': rec.get('Rating', 'N/A'),
                     'imdb_link': f"https://www.imdb.com/find?q={encoded_title}"
                 }
                 
                 # Try to Enrich with IMDb (Real Metadata)
                 try:
                    results = ia.search_movie(rec['Title'])
                    if results:
                        movie = results[0]
                        ia.update(movie)
                        if movie.get('cover url'):
                            card_data['poster'] = movie.get('cover url')
                        if movie.get('rating'):
                            card_data['rating'] = movie.get('rating')
                        card_data['imdb_link'] = f"https://www.imdb.com/title/tt{movie.movieID}/"
                 except: pass
                 
                 return jsonify({'response': response_text, 'card': card_data})

    # 4. Implicit Title Search (Fuzzy Logic against DB)
    all_titles = recommender.content_model.df['Title'].tolist()
    best_title_match = process.extractOne(user_message, all_titles)
    
    if best_title_match and best_title_match[1] > 80:
        matched_title = best_title_match[0]
        recs = recommender.recommend(user_id=None, title=matched_title)
        if recs:
            rec = recs[0]
            response_text = f"Ah, <b>{matched_title}</b>! Great choice. You might also like '<b>{rec['Title']}</b>'."
            
            # Prepare Fallback Card Data
            encoded_title = rec['Title'].replace(' ', '%20')
            seed = encoded_title.replace('%20', '')
            card_data = {
                'title': rec['Title'],
                'poster': f"https://picsum.photos/seed/{seed}/300/450",
                'rating': rec.get('Rating', 'N/A'),
                'imdb_link': f"https://www.imdb.com/find?q={encoded_title}"
            }
            
            # Try to Enrich with IMDb (Real Metadata)
            try:
                results = ia.search_movie(rec['Title'])
                if results:
                    movie = results[0]
                    ia.update(movie)
                    if movie.get('cover url'):
                        card_data['poster'] = movie.get('cover url')
                    if movie.get('rating'):
                        card_data['rating'] = movie.get('rating')
                    card_data['imdb_link'] = f"https://www.imdb.com/title/tt{movie.movieID}/"
            except: pass
            
            return jsonify({'response': response_text, 'card': card_data})

    # 5. Sentiment / Fallback
    blob = TextBlob(user_message)
    if blob.sentiment.polarity < -0.3:
        return jsonify({'response': "Feeling down? A Comedy might help!"})
    elif blob.sentiment.polarity > 0.3:
        return jsonify({'response': "Great mood! How about an Action movie?"})
    
    return jsonify({'response': "I'm not sure I understood. Try typing a genre (e.g., 'Horror') or a movie title!"})

@app.route('/analyze_sentiment', methods=['POST'])
def analyze_sentiment():
    text = request.json.get('text', '')
    blob = TextBlob(text)
    sentiment = blob.sentiment.polarity
    
    if sentiment > 0.1:
        mood = "Positive"
    elif sentiment < -0.1:
        mood = "Negative"
    else:
        mood = "Neutral"
        
    return jsonify({'sentiment': sentiment, 'mood': mood})

if __name__ == '__main__':
    # Check for GPU
    print("Checking GPU availability...")
    gpus = pd.api.types.is_list_like([]) # Dummy check
    try:
        import tensorflow as tf
        print(f"GPUs Available: {len(tf.config.list_physical_devices('GPU'))}")
    except:
        print("TensorFlow not detected or GPU check failed.")
        
    app.run(debug=True, host='0.0.0.0', port=5000)
