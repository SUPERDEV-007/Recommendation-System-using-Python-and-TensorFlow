# 🍿 Popcorn AI - Intelligent Movie Recommender

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-orange?style=for-the-badge&logo=tensorflow&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-green?style=for-the-badge&logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge&logo=docker&logoColor=white)

> A state-of-the-art **Hybrid Recommendation System** built for the modern web. It combines **Content-Based Filtering** and **Collaborative Filtering** to deliver personalized movie suggestions, wrapped in a beautiful Glassmorphism UI.

---

## 🚀 Key Features

### 🧠 **Hybrid AI Engine**
- **Dual-Model Architecture**: Combines TF-IDF/Embeddings (Content) with Matrix Factorization (User Behavior).
- **Cold Start Solved**: New users undergo a "Preference Onboarding" to get instant high-quality picks.

### 🤖 **Smart Chatbot ("PopcornBot")**
- **Natural Language Processing**: Understands queries like *"Recommend something like Inception"* or *"I'm feeling a horror movie"*.
- **Rich Responses**: Replies with interactive **Movie Cards** featuring posters, ratings, and IMDb links.
- **Robust Fallback**: Works seamlessly even if external APIs are down.

### 🎙️ **Voice & Smart Search**
- **Voice Commands**: Just click the 🎤 icon and say *"Wednesday"*.
- **Fuzzy Matching**: Handles typos gracefully (e.g., *"Wednesdy"* -> *"Wednesday"*).
- **Implicit Intent**: Typing *"It"* triggers a smart search for the movie, distinguishing it from common words.

### 📊 **Analytics Dashboard**
- **Interactive Charts**: Visualize Content Distribution and User Activity trends.
- **Business Insights**: Built-in Admin tools for data analysis.

### ✨ **Premium UI/UX**
- **Glassmorphism Design**: Modern, sleek interface with real-time background animations.
- **Watchlist**: Client-side **"My List"** feature using LocalStorage (No login required!).
- **Real-Time Metadata**: Fetches live Posters and Ratings via IMDb integration.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Python, Flask, Gunicorn |
| **AI/ML** | TensorFlow, Scikit-learn, TheFuzz, TextBlob |
| **Frontend** | HTML5, CSS3 (Glassmorphism), JavaScript (Vanilla) |
| **Data** | Pandas, Numpy, IMDbPY (Cinemagoer) |
| **Deployment** | Docker, Render/Heroku Support |

---

## 📦 Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/popcorn-ai.git
    cd popcorn-ai
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    python -m textblob.download_corpora
    ```

3.  **Train the Models**
    *(Runs once to generate the hybrid weights)*
    ```bash
    python generate_interactions.py
    python train.py
    ```

4.  **Run the Application**
    ```bash
    python app.py
    ```
    Visit `http://localhost:5000` in your browser.

---

## 🐳 Docker Support

Run the entire application in a container:

```bash
docker-compose up --build
```

---

## 📸 Screenshots

| Home Page | Chatbot |
|:---:|:---:|
| *(Add Screenshot)* | *(Add Screenshot)* |

---

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a Pull Request.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

Made with ❤️ by [Your Name]
