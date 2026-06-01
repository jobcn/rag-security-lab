RAG Security Lab: Demystifying LLMs and Vector Databases
🎯 Purpose and Capabilities
This repository is a pedagogical laboratory designed to unpack the "black box" of Generative AI. Built for security researchers and AI enthusiasts, it demonstrates how to construct a fully local, privacy-preserving Retrieval-Augmented Generation (RAG) architecture from scratch using historical HackerOne bug bounty reports.

What you will achieve and learn with this lab:

Conceptualize Vector Databases: Go beyond the buzzwords by visually projecting 384-dimensional mathematical embeddings into a 2D interactive space using PCA (Principal Component Analysis).

Master Semantic Search: Understand how AI calculates the L2 distance between a user query and a dataset to retrieve contextually relevant technical data, rather than relying on exact keyword matches.

Observe the RAG Pipeline: Trace the exact journey of data—from raw text ingestion and tokenization to context assembly and final LLM generation.

Practice Prompt Engineering & Alignment Bypass: Experiment with persona adoption and roleplaying (e.g., "Strict Security Auditor") to bypass the default ethical filters of models like Llama 3 when analyzing offensive security reports.

🚀 Step-by-Step Guide & Core AI Concepts
1. Infrastructure Setup
Set up the isolated environment and start the core engines (ChromaDB for memory, Ollama for reasoning).

Bash
# 1. Create and activate the Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Docker containers in the background
cd 02_infra
sudo docker-compose up -d
🧠 Core Concept: The API Abstraction. In modern AI architectures, the LLM is treated as a microservice. By isolating Ollama and ChromaDB in Docker containers, the Python scripts act merely as "clients" that query these "brains" over local HTTP APIs (Ports 11434 and 8000), simulating enterprise-grade deployments.

2. Initializing the Cognitive Engine (Llama 3)
Download the local weights for the Large Language Model.

Bash
# Pull the 8B parameter model into the Ollama container
sudo docker exec -it lab_ollama ollama run llama3

# Once the >>> prompt appears, type /bye to exit.
🧠 Core Concept: Local Inference & Parameters. You are downloading ~4.7 GB of pre-trained "weights" (the mathematical connections between neural layers). By running Llama 3 locally, the data never leaves your machine, ensuring zero-trust privacy for sensitive security operations.

3. Data Ingestion & Vectorization
Process the HackerOne reports and store them in the vector database.

Bash
# Return to the project folder and run the ingestion script
cd ../03_projects/lab_01_rag_hackerone
python3 02_ingest.py
🧠 Core Concept: Tokenization & Embeddings. The script (all-MiniLM-L6-v2) chunks the raw text, converts it into tokens, and translates them into a 384-dimensional vector array. This creates a mathematical map where semantically similar vulnerabilities (e.g., SSRF and RCE) are positioned physically close to each other in the database.

4. Visualizing the Semantic Space
Launch a local web interface to visually explore the database.

Bash
# Launch the Streamlit dashboard
streamlit run 04_viewer.py
# Access it via http://localhost:8501
🧠 Core Concept: Dimensionality Reduction (PCA). Humans cannot perceive 384 dimensions. The Principal Component Analysis (PCA) algorithm compresses this space into a 2D scatter plot while preserving relative distances. This acts as an "observability dashboard" to identify data clusters, detect semantic anomalies (outliers), and verify the quality of the embedding model.

5. Launching the Interactive RAG Agent
Start the terminal-based interactive chat to query your data.

Bash
# Launch the continuous chat loop
python3 05_generate.py
🧠 Core Concept: Retrieval-Augmented Generation & Attention. > * Retrieval: The script vectorizes your question, finds the closest matching HackerOne reports, and injects them into the prompt.

Attention: The Transformer architecture uses its "Attention Mechanism" to read the retrieved context, understand the technical exploitation logic (e.g., a specific payload), and formulate a precise answer, completely overriding its generic pre-trained knowledge and preventing hallucinations.
