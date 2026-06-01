import chromadb
from chromadb.utils import embedding_functions

# --- Configuration ---
CHROMA_HOST = "127.0.0.1"
CHROMA_PORT = 8000

print("[*] Connexion au moteur ChromaDB...")
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# On se connecte à la collection existante au lieu de la créer
collection = client.get_collection(
    name="hackerone_bugs",
    embedding_function=sentence_transformer_ef
)

# --- La Recherche Sémantique ---
# Tu peux modifier cette phrase pour tester le moteur
ma_recherche = "I bypassed the 2FA using a weak token generation"

print(f"[*] Génération de l'embedding pour : '{ma_recherche}'")
print("[*] Calcul des distances vectorielles dans ChromaDB...\n")

# On demande à ChromaDB les 3 documents mathématiquement les plus proches
results = collection.query(
    query_texts=[ma_recherche],
    n_results=3
)

# Affichage formaté des résultats
for i in range(len(results['ids'][0])):
    distance = results['distances'][0][i]
    titre = results['metadatas'][0][i]['title']
    extrait = results['documents'][0][i][:250].replace('\n', ' ')
    
    print(f"--- Résultat {i+1} (Distance géométrique : {distance:.4f}) ---")
    print(f"ID du rapport : {results['ids'][0][i]}")
    print(f"Titre         : {titre}")
    print(f"Extrait       : {extrait}...\n")
