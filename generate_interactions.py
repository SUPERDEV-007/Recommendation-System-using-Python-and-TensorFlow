import pandas as pd
import numpy as np
import random

def generate_user_interactions(num_users=500, num_interactions=5000):
    # Load content to get Content_IDs
    try:
        content_df = pd.read_csv('netflix_content.csv')
        # Ensure Content_ID exists (if not, recreate it like in the main app)
        if 'Content_ID' not in content_df.columns:
             content_df['Content_ID'] = content_df.reset_index().index.astype('int32')
             content_df.to_csv('netflix_content.csv', index=False)
             
        content_ids = content_df['Content_ID'].unique()
    except FileNotFoundError:
        print("Error: netflix_content.csv not found.")
        return

    # Generate Users
    users = range(num_users)
    
    # Generate Interactions
    data = {
        'User_ID': [],
        'Content_ID': [],
        'Rating': [], # 1-5 stars, or 0/1 for watched/not
        'Timestamp': []
    }
    
    print(f"Generating {num_interactions} interactions for {num_users} users...")
    
    for _ in range(num_interactions):
        u = random.choice(users)
        c = random.choice(content_ids)
        r = random.choices([1, 2, 3, 4, 5], weights=[0.1, 0.1, 0.2, 0.3, 0.3])[0] # Bias towards higher ratings
        
        data['User_ID'].append(u)
        data['Content_ID'].append(c)
        data['Rating'].append(r)
        data['Timestamp'].append(pd.Timestamp.now())
        
    interactions_df = pd.DataFrame(data)
    
    # Remove duplicates (user rating same movie twice)
    interactions_df.drop_duplicates(subset=['User_ID', 'Content_ID'], inplace=True)
    
    interactions_df.to_csv('user_interactions.csv', index=False)
    print(f"Generated 'user_interactions.csv' with {len(interactions_df)} rows.")

if __name__ == "__main__":
    generate_user_interactions()
