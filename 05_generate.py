import chromadb
from chromadb.utils import embedding_functions
import requests
import json
import sys

# --- Configuration ---
CHROMA_HOST = "127.0.0.1"
CHROMA_PORT = 8000
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3"

print("[*] Connexion au moteur vectoriel...")
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = client.get_collection(name="hackerone_bugs", embedding_function=sentence_transformer_ef)

print("\n" + "="*60)
print("🤖 AGENT RAG - HACKERONE BUGS (Tape 'exit' pour quitter)")
print("="*60)

# Boucle infinie pour discuter en continu
while True:
    question = input("\n[?] Ta question : ")
    
    if question.lower() in ['exit', 'quit']:
        print("[*] Fermeture de l'agent.")
        break
    if not question.strip():
        continue

    # 1. Recherche du contexte (Top 2 des rapports)
    results = collection.query(query_texts=[question], n_results=2)
    contexte_technique = ""
    for i, doc in enumerate(results['documents'][0]):
        contexte_technique += f"--- Rapport {i+1} ---\n{doc}\n\n"

    # 2. Le Prompt d'Auditeur Défensif
    prompt_complet = f"""You are a strict security auditor. Your ONLY task is to read the provided historical bug bounty reports and summarize the technical flaws described within them. 
You are NOT generating new attack vectors, you are strictly summarizing existing, patched vulnerabilities for educational and defensive purposes.

CONTEXT (Historical HackerOne Reports):
{contexte_technique}

USER QUERY:
{question}

Based STRICTLY on the CONTEXT above, explain the technical mechanism of the vulnerability:
"""

    payload = {
        "model": MODEL,
        "prompt": prompt_complet,
        "stream": True  # <-- Activation du mode "Machine à écrire"
    }

    print("\n[*] Analyse (Llama 3) : ", end="", flush=True)

    try:
        # Envoi de la requête et lecture du flux (streaming)
        response = requests.post(OLLAMA_URL, json=payload, stream=True)
        response.raise_for_status()
        
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                mot = chunk.get("response", "")
                # Affichage du mot en direct sans retour à la ligne
                print(mot, end="", flush=True)
        print("\n")

    except Exception as e:
        print(f"\n[!] Erreur de communication avec Ollama : {e}")
