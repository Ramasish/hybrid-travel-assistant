# 🚀 Hybrid AI Travel Assistant

## 🌟 Project Overview

This project builds a **hybrid AI travel assistant** combining semantic vector search and graph-based reasoning to deliver intelligent, contextual travel recommendations.

Key integrations:
- **Neo4j** for graph knowledge of travel locations, attractions, and hotels
- **Pinecone** for fast semantic vector retrieval
- **Sentence Transformers** for offline text embeddings
- **Async Python** for performance and responsiveness

Users interact via a natural language chat interface to get rich answers powered by semantic similarity and relational graph context.

---

## ✨ Features

- **Hybrid Retrieval Pipeline:** Combines Pinecone vector search with Neo4j graph traversal
- **Local Embeddings:** Uses `sentence-transformers` to avoid API limits
- **Asynchronous & Cached Queries:** Speeds up repeated queries and scalability
- **Context-Enriched AI Responses:** Stepwise reasoning synthesizing vector and graph data
- **Interactive CLI:** Simple, engaging natural language chat interface

---

## ⚙️ Setup Instructions

### 1. Clone the repository

git clone <repository-url>
cd <repository-folder>


### 2. Create Virtual Environment & Install Dependencies

python -m venv venv
source venv/bin/activate # Linux/macOS
venv\Scripts\activate # Windows

pip install -r requirements.txt

### 3. Configure Credentials

Create `config.py`:

PINECONE_API_KEY = "your_pinecone_api_key"
PINECONE_INDEX_NAME = "vietnam-travel"
PINECONE_VECTOR_DIM = 384

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "your_password"



### 4. Prepare Dataset

Place `vietnam_travel_dataset.json` in root folder.

### 5. Load Data into Neo4j

python loadtoneo4j.py

### 6. Upload Embeddings to Pinecone

python pinecone_upload.py

### 7. Launch Interactive Chat Assistant

python hybrid_chat.py

Try queries like:
create a romantic 4 day itinerary for Vietnam

---

## 📂 Code Structure

| File                 | Description                                       |
|----------------------|-------------------------------------------------|
| `loadtoneo4j.py`     | Load travel data into Neo4j graph database.     |
| `pinecone_upload.py` | Generate and upload vector embeddings to Pinecone. |
| `hybrid_chat.py`     | Interactive chat combining vector & graph retrievals. |
| `improvements.md`    | Writeup on system improvements and optimizations. |
| `vietnam_travel_dataset.json` | Sample travel data used.                  |

---

## 🔍 Design Highlights

- Hybrid system leverages strengths of vector search for flexible semantic understanding combined with graph database reasoning for rich contextual information.
- Sentence-Transformers embeddings allow offline vector generation avoiding API limits.
- Async calls and caching improve latency and scalability.
- Prompt engineering guides AI for stepwise, interpretable answers.
- Simulated AI responses allow system operation without OpenAI API keys.

---

## 🚀 Potential Extensions

- Integrate actual OpenAI GPT chat completions for dynamic responses.
- Expand prompt engineering with more complex reasoning chains.
- Scale Neo4j & Pinecone infrastructure for millions of nodes.
- Build a web or mobile UI for enhanced user experience.
- Incorporate live travel APIs for real-time recommendations.

---

## 🖼️ Screenshots / Demo


![Neo4j Travel Graph](Neo4j_Travel_Graph.png)  
_Sample visualization of travel locations and relations in Neo4j._

![Pinecone Vector Index](Pinecone_Index.png)  
_Screenshot showing vectors indexed successfully in Pinecone dashboard._



---

## 🙏 Acknowledgments

Thanks to Blue Enigma Labs for the project challenge and data.


---

## 📬 Contact

For questions or collaboration:  
[ramasishparida@gmail.com](mailto:ramasishparida@gmail.com)
