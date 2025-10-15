import asyncio
import hashlib
from typing import List, Dict
from pinecone import Pinecone, ServerlessSpec
from neo4j import AsyncGraphDatabase
from sentence_transformers import SentenceTransformer
import config


# Config

TOP_K = 5
INDEX_NAME = config.PINECONE_INDEX_NAME


# Initialize clients

pc = Pinecone(api_key=config.PINECONE_API_KEY)

# Create Pinecone index if not exists
existing_indexes = pc.list_indexes().names()
if INDEX_NAME not in existing_indexes:
    print(f"Creating managed index: {INDEX_NAME}")
    pc.create_index(
        name=INDEX_NAME,
        dimension=config.PINECONE_VECTOR_DIM,
        metric="cosine",
        spec=ServerlessSpec(cloud="gcp", region="us-east1-gcp")
    )
else:
    print(f"Index {INDEX_NAME} already exists.")

index = pc.Index(INDEX_NAME)

# Neo4j async client
driver = AsyncGraphDatabase.driver(
    config.NEO4J_URI, auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
)

# Embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Caches
embedding_cache: Dict[str, List[float]] = {}
graph_cache: Dict[str, List[Dict]] = {}

def compute_cache_key(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

async def embed_text(text: str) -> List[float]:
    key = compute_cache_key(text)
    if key in embedding_cache:
        return embedding_cache[key]
    embedding = embedding_model.encode([text])[0].tolist()
    embedding_cache[key] = embedding
    return embedding

async def pinecone_query(query_text: str, top_k=TOP_K):
    vec = await embed_text(query_text)
    res = index.query(vector=vec, top_k=top_k, include_metadata=True, include_values=False)
    print(f"DEBUG: Pinecone top {top_k} results count: {len(res['matches'])}")
    return res["matches"]

async def fetch_graph_context(node_ids: List[str]) -> List[Dict]:
    key = ",".join(sorted(node_ids))
    if key in graph_cache:
        return graph_cache[key]
    facts = []
    async with driver.session() as session:
        for nid in node_ids:
            q = (
                "MATCH (n:Entity {id:$nid})-[r]-(m:Entity) "
                "RETURN type(r) AS rel, labels(m) AS labels, m.id AS id, "
                "m.name AS name, m.type AS type, m.description AS description "
                "LIMIT 10"
            )
            recs = await session.run(q, nid=nid)
            async for r in recs:
                facts.append({
                    "source": nid,
                    "rel": r["rel"],
                    "target_id": r["id"],
                    "target_name": r["name"],
                    "target_desc": (r["description"] or "")[:400],
                    "labels": r["labels"]
                })
    graph_cache[key] = facts
    print(f"DEBUG: Graph facts retrieved count: {len(facts)}")
    return facts

def search_summary(pinecone_matches: List[Dict], graph_facts: List[Dict]) -> str:
    vec_summary = ", ".join(set(m['metadata'].get('name', '') for m in pinecone_matches[:3]))
    graph_summary = ", ".join(set(f['target_name'] for f in graph_facts[:3]))
    return f"Summary:\n- Top places: {vec_summary}\n- Related facts: {graph_summary}\n"

def build_prompt(user_query, pinecone_matches, graph_facts):
    system = (
        "You are a helpful travel assistant. Use the semantic search results "
        "and graph contextual facts to answer the user's query. "
        "Think step-by-step and provide clear, concise answers, referencing node IDs."
    )
    vec_context = [
        f"- id:{m['id']}, name:{m['metadata'].get('name')}, type:{m['metadata'].get('type')}"
        for m in pinecone_matches[:5]
    ]
    graph_context = [
        f"- ({f['source']}) -[{f['rel']}]-> ({f['target_id']}) {f['target_name']}: {f['target_desc']}"
        for f in graph_facts[:10]
    ]
    prompt_messages = [
        {"role": "system", "content": system},
        {"role": "user", "content":
            f"User query: {user_query}\n"
            "Step 1: Consider the following top semantic matches:\n" + "\n".join(vec_context) + "\n"
            "Step 2: Also consider the related graph facts:\n" + "\n".join(graph_context) + "\n"
            "Step 3: Please provide a detailed, step-by-step answer referencing node IDs."
        }
    ]
    return prompt_messages

def call_chat(prompt_messages, pinecone_matches, graph_facts):
    # Generate a simulated/heuristic response
    places = [m['metadata'].get('name','Unknown') for m in pinecone_matches]
    neighbors = [f"{f['target_name']} ({f['rel']})" for f in graph_facts]
    response = f"Here's a suggested itinerary:\n"
    for i, place in enumerate(places[:3], 1):
        response += f"{i}. Visit {place} (refer node ID: {pinecone_matches[i-1]['id']})\n"
    response += "\nNearby points of interest:\n"
    for i, neighbor in enumerate(neighbors[:5], 1):
        response += f"{i}. {neighbor}\n"
    response += "\nNote: This is a simulated response based on vector and graph data.\n"
    return response


# Async CLI

async def interactive_chat():
    print("Hybrid travel assistant with caching and async support. Type 'exit' to quit.")
    while True:
        query = input("\nEnter your travel question: ").strip()
        if not query or query.lower() in ("exit", "quit"):
            break
        pinecone_results = await pinecone_query(query)
        match_ids = [m["id"] for m in pinecone_results]
        graph_results = await fetch_graph_context(match_ids)
        prompt = build_prompt(query, pinecone_results, graph_results)
        answer = call_chat(prompt, pinecone_results, graph_results)
        print("\n=== Assistant Answer ===")
        print(answer)
        print("=== End ===")
        
if __name__ == "__main__":
    asyncio.run(interactive_chat())