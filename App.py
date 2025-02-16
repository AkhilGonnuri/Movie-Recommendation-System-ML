import pickle
import streamlit as st
import requests
import os

# Function to fetch movie details
def fetch_movie_details(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
    data = requests.get(url)
    data = data.json()
    return data

def fetch_keywords(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/keywords?api_key=8265bd1679663a7ea12ac168da84d2e8"
    data = requests.get(url)
    data = data.json()
    keywords = data.get('keywords', [])[:5]
    keyword_names = [keyword['name'] for keyword in keywords]
    return keyword_names

# Function to fetch movie cast
def fetch_cast(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/credits?api_key=8265bd1679663a7ea12ac168da84d2e8"
    data = requests.get(url)
    data = data.json()
    cast = data.get('cast', [])[:5]
    return cast

# Function to fetch movie posters
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
    data = requests.get(url)
    data = data.json()
    poster_path = data.get('poster_path')
    if poster_path:
        return f"https://image.tmdb.org/t/p/w500/{poster_path}"
    return ""

# Fetch movie recommendations
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movie_names, recommended_movie_posters, recommended_movie_cast, recommended_movie_keywords = [], [], [], []
    
    for i in distances[1:6]:  # Recommend top 5 movies
        if i[0] < len(movies):
            movie_id = movies.iloc[i[0]]['id']  # Ensure 'id' exists
            recommended_movie_posters.append(fetch_poster(movie_id))
            recommended_movie_names.append(movies.iloc[i[0]]['title'])
            recommended_movie_cast.append(fetch_cast(movie_id))
            recommended_movie_keywords.append(fetch_keywords(movie_id))
            
    return recommended_movie_names, recommended_movie_posters, recommended_movie_cast, recommended_movie_keywords

# Load movie data with error handling
try:
    movies = pickle.load(open(os.path.join(os.path.dirname(__file__), 'movie_list.pkl'), 'rb'))
    similarity = pickle.load(open(os.path.join(os.path.dirname(__file__), 'similarity.pkl'), 'rb'))
except FileNotFoundError:
    st.error("Movie data files not found. Please check the file paths and try again.")
    st.stop()

# Set page config
st.set_page_config(
    page_title='Cinemania - Discover Your Movie Journey',
    page_icon='🎬',
    layout='wide'
)

# Page title and description
st.markdown(
    """
    <div style='text-align: center;'>
        <h1 style='font-size: 3rem; color: #FFC700; text-shadow: 2px 2px #000000;'>🎥 Welcome to Movie Recommendation System 🍿</h1>
        <p>🎉 Get ready to unlock a treasure trove of cinematic gems!</p>
        <p>🔍 Uncover hidden movie masterpieces and unearth underrated classics.</p>
        <p>🌟 Expand your movie horizons and broaden your film knowledge.</p>
        <p>🍿 Grab your popcorn, sit back, and let our model guide you through an unforgettable movie journey.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Movie selection
st.subheader("Select a movie to get recommendations")

movie_list = movies['title'].values
selected_movie = st.selectbox("Search for a movie", movie_list)

# Recommendations on the main screen
if st.button('Show Recommendation'):
    recommended_movie_names, recommended_movie_posters, recommended_movie_cast, recommended_movie_keywords = recommend(selected_movie)
    num_movies = min(5, len(recommended_movie_names))  # Show up to 5 recommendations
    for i in range(num_movies):
        columns = st.columns([1, 3])
        with columns[0]:
            st.image(recommended_movie_posters[i], width=250, caption=recommended_movie_names[i])
        with columns[1]:
            st.markdown(f"### {recommended_movie_names[i]}")
            movie_details = fetch_movie_details(movies[movies['title'] == recommended_movie_names[i]].iloc[0]['id'])
            st.write(f"Release Year: {movie_details['release_date'][:4]}")
            st.write(f"Genres: {', '.join([genre['name'] for genre in movie_details['genres']])}")
            st.write("Cast: " + ", ".join(actor['name'] for actor in recommended_movie_cast[i]))
            st.write(f"Keywords: {', '.join(recommended_movie_keywords[i])}")
        st.markdown("---")

# Footer
st.markdown(
    """
    <div style='text-align: center;'>
        <p style='font-size: 1.2rem; color: #666;'>Created  by Team 9 </p>
    </div>
    """,
    unsafe_allow_html=True
)
