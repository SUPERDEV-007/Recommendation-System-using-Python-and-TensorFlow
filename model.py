import pandas as pd
import tensorflow as tf
from tensorflow.keras import layers, Model
import numpy as np
import os

class RecommenderSystem:
    def __init__(self, data_path='netflix_content_2023.csv'):
        self.data_path = data_path
        self.model = None
        self.df = None
        self.content_map = {}
        
    def load_and_preprocess(self):
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"{self.data_path} not found. Please run generate_data.py first.")
            
        self.df = pd.read_csv(self.data_path)
        
        # Clean 'Hours Viewed'
        if self.df['Hours Viewed'].dtype == 'object':
            self.df['Hours Viewed'] = self.df['Hours Viewed'].str.replace(',', '', regex=False).astype('int64')
            
        # Drop duplicates/missing
        self.df.dropna(subset=['Title'], inplace=True)
        self.df.drop_duplicates(subset=['Title'], inplace=True)
        
        # Create IDs
        self.df['Content_ID'] = self.df.reset_index().index.astype('int32')
        self.df['Language_ID'] = self.df['Language Indicator'].astype('category').cat.codes
        self.df['ContentType_ID'] = self.df['Content Type'].astype('category').cat.codes
        
        # Map for quick lookup
        self.content_map = dict(zip(self.df['Title'].str.lower(), self.df['Content_ID']))
        
    def build_model(self):
        num_contents = self.df['Content_ID'].nunique()
        num_languages = self.df['Language_ID'].nunique()
        num_types = self.df['ContentType_ID'].nunique()

        content_input = layers.Input(shape=(1,), dtype=tf.int32, name='content_id')
        language_input = layers.Input(shape=(1,), dtype=tf.int32, name='language_id')
        type_input = layers.Input(shape=(1,), dtype=tf.int32, name='content_type')

        content_embedding = layers.Embedding(input_dim=num_contents+1, output_dim=32)(content_input)
        language_embedding = layers.Embedding(input_dim=num_languages+1, output_dim=8)(language_input)
        type_embedding = layers.Embedding(input_dim=num_types+1, output_dim=4)(type_input)

        content_vec = layers.Flatten()(content_embedding)
        language_vec = layers.Flatten()(language_embedding)
        type_vec = layers.Flatten()(type_embedding)

        combined = layers.Concatenate()([content_vec, language_vec, type_vec])
        x = layers.Dense(64, activation='relu')(combined)
        x = layers.Dense(32, activation='relu')(x)
        output = layers.Dense(num_contents, activation='softmax')(x)

        self.model = Model(inputs=[content_input, language_input, type_input], outputs=output)
        self.model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

    def train(self, epochs=5):
        print("Training model...")
        self.model.fit(
            x={
                'content_id': self.df['Content_ID'],
                'language_id': self.df['Language_ID'],
                'content_type': self.df['ContentType_ID']
            },
            y=self.df['Content_ID'],
            epochs=epochs,
            batch_size=16, # Smaller batch size for small dataset
            verbose=1
        )
        print("Training complete.")

    def recommend(self, title, top_k=5):
        title_lower = title.lower()
        if title_lower not in self.content_map:
            return None
        
        content_id = self.content_map[title_lower]
        row = self.df[self.df['Content_ID'] == content_id].iloc[0]
        
        # Create input for prediction
        # We want to find what's similar to THIS content. 
        # In this self-supervised setup, the model learns to associate features with the content itself.
        # To find "similar" items, we can look at the embedding space or use the model's prediction 
        # (which essentially predicts itself, but the softmax layer gives probabilities distributed across all items).
        # A high probability for ANOTHER item 'B' when input is 'A' implies 'B' is similar to 'A' 
        # in the context of what the model learned (features -> content ID).
        
        predictions = self.model.predict({
            'content_id': np.array([content_id]),
            'language_id': np.array([row['Language_ID']]),
            'content_type': np.array([row['ContentType_ID']])
        })

        # Get top K + 1 (excluding itself if possible, but the model predicts itself highest usually)
        # So we take top K+1 and remove the input item if it's there
        top_indices = predictions[0].argsort()[-(top_k+1):][::-1]
        
        # Filter out the input item itself from recommendations if present
        top_indices = [idx for idx in top_indices if idx != content_id][:top_k]
        
        recommendations = self.df[self.df['Content_ID'].isin(top_indices)]
        return recommendations[['Title', 'Language Indicator', 'Content Type', 'Hours Viewed']].to_dict('records')

if __name__ == "__main__":
    # Test run
    recommender = RecommenderSystem()
    recommender.load_and_preprocess()
    recommender.build_model()
    recommender.train(epochs=5)
    print(recommender.recommend("Wednesday"))
