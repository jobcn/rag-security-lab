import streamlit as st
import chromadb
import pandas as pd
import plotly.express as px
from sklearn.decomposition import PCA
from chromadb.utils import embedding_functions

st.set_page_config(page_title="ChromaDB Viewer", layout="wide")
st.title("ChromaDB Viewer - HackerOne Bugs")

try:
    client = chromadb.HttpClient(host="127.0.0.1", port=8000)
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_collection(name="hackerone_bugs", embedding_function=sentence_transformer_ef)
    
    # Récupération des embeddings pour la cartographie
    data = collection.get(include=["metadatas", "documents", "embeddings"])
    
    if data["ids"]:
        st.success(f"Connexion réussie : {len(data['ids'])} rapports chargés.")
        
        st.subheader("Cartographie de la base vectorielle (PCA 2D)")
        st.markdown("Chaque point représente un rapport. Les clusters (groupements) indiquent des vulnérabilités sémantiquement similaires.")
        
        # Compression des 384 dimensions en 2D
        pca = PCA(n_components=2)
        embeddings_2d = pca.fit_transform(data["embeddings"])
        
        df_pca = pd.DataFrame({
            "Axe Sémantique X": embeddings_2d[:, 0],
            "Axe Sémantique Y": embeddings_2d[:, 1],
            "Titre du Rapport": [m["title"] for m in data["metadatas"]],
            "ID": data["ids"]
        })
        
        # Création du graphique de base
        fig = px.scatter(
            df_pca, x="Axe Sémantique X", y="Axe Sémantique Y", 
            hover_data=["Titre du Rapport", "ID"],
            color_discrete_sequence=['#1f77b4']
        )
        fig.update_traces(marker=dict(size=8, opacity=0.7))

        st.subheader("Testeur de Distance Sémantique")
        query = st.text_input("Tape un concept de faille (ex: CORS misconfiguration) :")
        
        if query:
            # 1. Vectorisation et projection 2D de la requête
            query_embedding = sentence_transformer_ef([query])
            query_2d = pca.transform(query_embedding)
            
            # 2. Ajout de l'étoile rouge sur le graphique
            fig.add_scatter(
                x=[query_2d[0][0]], 
                y=[query_2d[0][1]], 
                mode='markers',
                marker=dict(color='red', size=15, symbol='star'),
                name='Ta Requête (Cible)'
            )
            
            # 3. Affichage du graphique mis à jour
            st.plotly_chart(fig, use_container_width=True)

            # 4. Requête à la base de données et affichage des distances
            results = collection.query(query_texts=[query], n_results=5)
            st.write("### Résultats :")
            
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                titre = results['metadatas'][0][i]['title']
                
                color = "green" if distance < 0.4 else "orange" if distance < 0.6 else "red"
                st.markdown(f"- :{color}[**Distance {distance:.4f}**] | {titre} *(ID: {results['ids'][0][i]})*")
        else:
            # Affichage normal du graphique si aucune recherche n'est en cours
            st.plotly_chart(fig, use_container_width=True)
                
    else:
        st.warning("La connexion a réussi mais la collection est vide.")

except Exception as e:
    st.error(f"Erreur : {e}")
