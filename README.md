# SG-HR Assistant

![Python](https://img.shields.io/badge/python-3.11-blue) ![LangChain](https://img.shields.io/badge/langchain-latest-teal) ![Ollama](https://img.shields.io/badge/ollama-0.17.4-black) ![ChromaDB](https://img.shields.io/badge/chromadb-latest-orange) ![Streamlit](https://img.shields.io/badge/streamlit-latest-red) ![Docker](https://img.shields.io/badge/docker-ready-blue) ![License](https://img.shields.io/badge/license-MIT-green)

This is an AI-powered assistant specializing in Singapore employment law and manpower regulations. It provides grounded answers sourced from Singapore government publications and related references, covering topics such as CPF obligations, Employment Act provisions, Ministry of Manpower (MOM) regulations, and employee contract requirements, aimed at helping employers make informed decisions to manage their workforce.

The assistant retrieves answers from a curated corpus consisting of Wikipedia's Singapore-specific employment articles and the Singapore Employment Act (amended 2021), using a Retrieval Augmented Generation (RAG) architecture to ensure that answers are grounded in facts rather than generated from general knowledge. It runs entirely on-premise to ensure data privacy and eliminate API costs, reflecting the cost and privacy constraints prevalent in real-world SME deployments. The assistant is built with Ollama (Mistral 7B) for local inference, with ChromaDB as its vector store, and Streamlit as its front end, all orchestrated by LangChain.

## Installation
*Disclaimer: This project is developed and tested on Ubuntu 20.04. All commands assume a Linux environment. Users on Windows or macOS may encounter differences in Docker networking, GPU access, and shell commands (e.g. Powershell vs. bash syntax). Compatibility is not guaranteed outside of Ubuntu.*

The assistant can be started either locally or via Docker. The hardware requirements for both are as listed, followed by the installation steps below:

- NVIDIA GPU with minimum 6GB VRAM, 8GB system RAM

1. **Local Setup** (*skip this step if running via Docker* ) - Make sure `Python 3.11`, `pip`, and `venv` are installed and that the virtual `Python` environment is activated with the correct dependencies:

```
# Ensure Python 3.11, pip, and venv are installed
sudo apt install python3.11 python3.11-venv python3-pip -y

# Create and activate a virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

```
 
2. **Ollama (Mistral)** - Both options require Ollama with Mistral pulled and a populated environment file (more on that below). Here are the steps to install Ollama and Mistral: 

```
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull Mistral 7B (Q4 quantization, ~4GB)
ollama pull mistral

# Verify GPU is being used during inference
# Run this in one terminal, check nvidia-smi in a second terminal simultaneously
ollama run mistral "hello"
```

3. **Environment Setup** - Both `.env.example` and `.env.docker` are provided in the project root directory. To set it up, simply change the file name accordingly, based on whichever path (local or Docker) that you chose:
```
# Use this command if you choose to run the app locally
cp .env.example .env

# Use this command if you choose to run the app via Docker
cp .env.docker.example .env.docker
```
Here's a breakdown of the contents in both `.env` files:
```
# The following variables should be set in your .env file:
#
# OLLAMA_MODEL=mistral         <- The Ollama model to use
# CHROMA_DB_PATH=./chroma_db   <- Path for ChromaDB
# DATA_PATH=./src/data         <- Path to source documents
# CHUNK_SIZE=500               <- Number of characters per document chunk
# CHUNK_OVERLAP=50             <- Character overlap between consecutive chunks
# TOP_K_RESULTS=6              <- Number of chunks retrieved per query
#
```
The Ollama base URL is the key distinction between the local and Docker `.env` files. Locally, the app and Ollama run on the same machine, so the app can reach Ollama directly via `localhost`. Inside the Docker container, however, `localhost` refers to the container itself rather than your host machine, so a different `hostname` is needed to bridge the two. The differences are shown here:
```
# For local (.env), Ollama is accessible at localhost:
# OLLAMA_BASE_URL=http://localhost:11434

# For Docker (.env.docker), the app runs inside a container
# and must reach Ollama on the host machine via:
# OLLAMA_BASE_URL=http://host.docker.internal:11434
```

## Usage

Once installation is complete, start Ollama before starting the app.

**Running Locally:**

Start Ollama, then launch the Streamlit app:

```
# Start Ollama
ollama serve

# In a separate terminal, launch the app
streamlit run src/app.py
```
**Running via Docker:** 

When running via Docker, Ollama must bind to all network interfaces so the container can reach it via `host.docker.internal`. Start Ollama with the following command instead:
```
# Stop any existing Ollama instance first to prevent preemptive runs
sudo systemctl stop ollama

# Restart Ollama with host binding
OLLAMA_HOST=0.0.0.0 ollama serve
```

Then, launch the app in a separate terminal with this command:
```
docker run -p 8501:8501 --env-file .env.docker -v $(pwd)/chroma_db:/usr/src/app/chroma_db --add-host=host.docker.internal:host-gateway hr-assistant
```


## Roadmap

Future iterations of the app could include the following improvements and features:
* **Conversation memory** for the assistant to retain context throughout multi-turn interactions.
* **FastAPI integration** to expose the RAG as REST API, allowing integration into external applications and workflows beyond the Streamlit interface.
* **RAGAS evaluation** to systematically assess the assistant's retrieval and generation performance.
* **Corpus expansion** to enhance the assistant's knowledge base with additional Singapore employment resources, such as MOM advisories and CPF Board guidelines.
* **Docker GPU passthrough** via the Nvidia Container Toolkit to enable running both the model and app within the same container.
* **Cloud Deployment** to remove the need for local installation and Ollama dependency.

## Acknowledgements

The following resources were integral in building this project:

* **Knowledge base**: Wikipedia and Singapore government sources including MOM, CPF Board, and Singapore Statutes Online (Employment Act 1968, amended 2021) for building the corpus. Hugging Face for corpus exploration during development.
* **Tools**: Ollama for the LLM inference and embeddings, ChromaDB for the vector store, Docker for app containerization.
* **Frameworks**: LangChain for orchestrating the retrieval, prompting, and generation pipeline. Streamlit for building the front-end interface.
* **Documentation and Guides**: LangChain documentation (for [Ollama](https://docs.langchain.com/oss/python/integrations/providers/ollama) and [Chroma](https://docs.langchain.com/oss/javascript/integrations/vectorstores/chroma#query-directly) integration), [Streamlit](https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps) and [Docker](https://docker-curriculum.com/) guides.

## Project Status

Complete. Future work outlined in the Roadmap.

## License

[MIT](https://choosealicense.com/licenses/mit/)
