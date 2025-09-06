# run inside activated .venv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest_models

# 1) embeddings
model = SentenceTransformer('all-MiniLM-L6-v2')  # small, fast, good for semantic search
texts = [
    "Component: CouponForm.tsx handles coupon input and shows error messages.",
    "Backend: coupon_service.py applies coupons and returns success/fail."
]
embs = model.encode(texts).tolist()
print("Got embeddings shape:", len(embs), "x", len(embs[0]))

# 2) qdrant client (default local)
client = QdrantClient(url="http://localhost:6333")
# create collection (delete if exists)
try:
    client.recreate_collection(
        collection_name="code_snippets",
        vectors_config=rest_models.VectorParams(size=len(embs[0]), distance=rest_models.Distance.COSINE)
    )
except Exception as e:
    print("Recreate collection error:", e)

# upsert points
points = [
    rest_models.PointStruct(id=i, vector=emb, payload={"text": texts[i]})
    for i, emb in enumerate(embs)
]
client.upsert(collection_name="code_snippets", points=points)
print("Upserted points. Querying...")

resp = client.search(collection_name="code_snippets", query_vector=embs[0], limit=2)
for r in resp:
    print("Found:", r.payload)
