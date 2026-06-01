import json
import chromadb
from chromadb.utils import embedding_functions

# --- Configuration ---
DATASET_PATH = "../../01_datasets/hackerone_reports/cleaned_hackerone.json"
CHROMA_HOST = "127.0.0.1"
CHROMA_PORT = 8000
LIMIT = 500 # On limite à 500 rapports pour que le lab soit rapide à initialiser

print("[*] Connexion au moteur ChromaDB (Docker)...")
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)

print("[*] Chargement du modèle d'embedding en RAM...")
# Télécharge et charge le modèle de vectorisation localement
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

print("[*] Création de la collection vectorielle...")
collection = client.get_or_create_collection(
    name="hackerone_bugs",
    embedding_function=sentence_transformer_ef
)

print(f"[*] Lecture des données depuis {DATASET_PATH}...")
reports = []
with open(DATASET_PATH, "r", encoding="utf-8") as f:
    for line in f:
        reports.append(json.loads(line))
        if len(reports) >= LIMIT:
            break

# Préparation des données au format attendu par ChromaDB
ids = [str(r["id"]) for r in reports]
# On s'assure de ne vectoriser que du texte pur
documents = [str(r["vulnerability_information"]) for r in reports]
metadatas = [{"title": str(r["title"])} for r in reports]

print(f"[*] Début de la vectorisation et de l'ingestion de {len(ids)} rapports...")
# On découpe l'envoi par lots (batches) pour ne pas saturer l'API Docker
BATCH_SIZE = 100
for i in range(0, len(ids), BATCH_SIZE):
    batch_ids = ids[i:i+BATCH_SIZE]
    batch_docs = documents[i:i+BATCH_SIZE]
    batch_meta = metadatas[i:i+BATCH_SIZE]
    
    print(f"    -> Ingestion du lot {i} à {i + len(batch_ids)}...")
    
    # La fonction add() passe d'abord les "documents" dans le modèle d'embedding, 
    # génère les vecteurs, puis envoie le tout (vecteurs + ID + metadatas) à ChromaDB
    collection.add(
        ids=batch_ids,
        documents=batch_docs,
        metadatas=batch_meta
    )

print("[+] Ingestion terminée. La mémoire vectorielle est prête.")
