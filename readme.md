# Jira Semantic Spotter

## 📌 Overview
Jira Semantic Spotter is a semantic search assistant for Jira tickets. 
It allows users to query tickets in natural language (e.g., "cannot login with valid credentials") 
and retrieves the most relevant Jira issues from an Excel dataset using embeddings and ChromaDB.

---

## ⚙️ Features
- Natural language query support
- Embedding-based semantic search
- ChromaDB vector store for persistence
- Flask-based interactive chat UI
- Session management (chat resets on reload)
- Test suite for evaluating retrieval accuracy

---

## 📂 Project Structure
SemanticSpotterProject/
│── src/
│   ├── app.py              # Flask UI
│   ├── jiraSpotter.py      # Core embedding + retrieval pipeline
│   ├── config.py           # Config (API keys, paths, constants)
│   ├── cache.py            # Query caching with pickle
│   ├── tests.py            # Retrieval accuracy tests
│   │
│   ├── data/
│   │   ├── jira_defects.xlsx   # Jira issues dataset
│   │
│   ├── templates/
│   │   ├── index.html          # UI template
│   ├── static/
│   │   ├── styles.css          # css file
│   │
│   ├── requirements.txt    # Python dependencies

---

## 🚀 Setup Instructions

### 1️. Clone Repository
git clone https://github.com/sumishra-git/SemanticSpotterProject.git
cd SemanticSpotterProject

### 2.Create Virtual Environment
python3 -m venv venv
source venv/bin/activate

### 3. Install Dependencies
pip install -r src/requirements.txt

### 4. Set Environment Variables
Update config.py with: OPENAI_API_KEY

### 5. Run Flask App
python src/app.py
Access the UI at: http://127.0.0.1:5000/

### 6. Run Tests
Evaluate retrieval accuracy: python src/tests.py