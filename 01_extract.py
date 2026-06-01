from datasets import load_dataset
import os

print("[*] Étape 1 : Téléchargement du dataset HackerOne (Split: train)...")
# La librairie gère le téléchargement et la mise en cache automatiquement
dataset = load_dataset("Hacker0x01/hackerone_disclosed_reports", split="train")

print(f"[+] Succès : {len(dataset)} rapports téléchargés en mémoire volatile.")

print("[*] Étape 2 : Filtrage pour éliminer le bruit sémantique...")
# On ne garde que les 3 colonnes vitales pour notre IA
cleaned_dataset = dataset.select_columns(["id", "title", "vulnerability_information"])

# On définit le chemin vers ton dossier "frigo" (01_datasets)
# Le script remonte de deux dossiers (../../) pour trouver la racine du lab
output_dir = "../../01_datasets/hackerone_reports"
output_file = f"{output_dir}/cleaned_hackerone.json"

# Création du dossier s'il n'existe pas encore
os.makedirs(output_dir, exist_ok=True)

print(f"[*] Étape 3 : Sauvegarde sur le SSD dans {output_file}...")
# On exporte au format JSON (plus facile à lire pour nous et pour ChromaDB plus tard)
cleaned_dataset.to_json(output_file, force_ascii=False)

print("\n[+] Terminé ! Voici un aperçu du premier rapport extrait :")
print("-" * 50)
print(f"ID: {cleaned_dataset[0]['id']}")
print(f"Titre: {cleaned_dataset[0]['title']}")
print(f"Extrait du contenu: {cleaned_dataset[0]['vulnerability_information'][:150]}...")
print("-" * 50)
