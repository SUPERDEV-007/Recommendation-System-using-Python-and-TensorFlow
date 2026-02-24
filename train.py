from models.hybrid_model import HybridRecommender
import os

def train_and_save():
    print("Starting offline training...")
    
    # Initialize Recommender
    recommender = HybridRecommender()
    
    # 1. Content Model
    print("\n--- Training Content Model ---")
    recommender.content_model.load_and_preprocess()
    recommender.content_model.build_model()
    recommender.content_model.train(epochs=5) # Full training
    recommender.content_model.save_model()
    
    # 2. Collaborative Model
    print("\n--- Training Collaborative Model ---")
    recommender.collab_model.load_data()
    recommender.collab_model.build_model()
    recommender.collab_model.train(epochs=5) # Full training
    recommender.collab_model.save_model()
    
    print("\nTraining complete! Models saved to models/saved/")

if __name__ == "__main__":
    train_and_save()
