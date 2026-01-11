# Utilidad para inicializar y exponer los modelos LLM usados en el sistema.
# - llama_llm: modelo ligero para texto/bot/herramientas (llama3.1)
# - gemma_llm: modelo multimodal para imagen-a-descripción (gemma3)

from langchain_ollama.chat_models import ChatOllama

# Modelo ligero para texto/bot/herramientas
llama_llm = ChatOllama(
    model="llama3.1",
    temperature=0.1,
    max_tokens=1024,
    base_url="http://localhost:11434",
)

# Modelo multimodal para imagen-a-descripción
gemma_llm = ChatOllama(
    model="gemma3",
    temperature=0.1,
    max_tokens=1024,
    base_url="http://localhost:11434",
)
