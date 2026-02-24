import pandas as pd
import numpy as np
import random

def generate_synthetic_data(num_rows=100):
    titles = [
        "Wednesday", "Stranger Things", "The Witcher", "Squid Game", "Bridgerton", 
        "The Queen's Gambit", "Money Heist", "Dark", "Ozark", "The Crown",
        "Black Mirror", "Mindhunter", "Narcos", "House of Cards", "Peaky Blinders",
        "Lupin", "Sex Education", "Elite", "La Casa de Papel", "Emily in Paris",
        "The Umbrella Academy", "You", "Lucifer", "Cobra Kai", "Sweet Tooth",
        "Shadow and Bone", "The Sandman", "Ginny & Georgia", "Outer Banks", "Manifest",
        "Breaking Bad", "Better Call Saul", "Friends", "The Office", "Seinfeld",
        "Grey's Anatomy", "Supernatural", "Gilmore Girls", "Suits", "Community",
        "Brooklyn Nine-Nine", "The Good Place", "Parks and Recreation", "New Girl", "Glee",
        "Arrested Development", "Schitt's Creek", "Kim's Convenience", "Derry Girls", "Heartstopper"
    ]
    
    # Extend titles if we need more rows
    if num_rows > len(titles):
        titles += [f"Synthetic Movie {i}" for i in range(len(titles), num_rows)]
    
    data = {
        'Title': titles[:num_rows],
        'Available Globally?': [random.choice(['Yes', 'No']) for _ in range(num_rows)],
        'Release Date': [f"{random.randint(2010, 2023)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}" for _ in range(num_rows)],
        'Hours Viewed': [f"{random.randint(10000, 1000000):,}" for _ in range(num_rows)],
        'Language Indicator': [random.choice(['English', 'Spanish', 'Korean', 'French', 'German']) for _ in range(num_rows)],
        'Content Type': [random.choice(['TV Show', 'Movie', 'Documentary']) for _ in range(num_rows)]
    }
    
    df = pd.DataFrame(data)
    df.to_csv('netflix_content_2023.csv', index=False)
    print(f"Generated 'netflix_content_2023.csv' with {num_rows} rows.")

if __name__ == "__main__":
    generate_synthetic_data()
