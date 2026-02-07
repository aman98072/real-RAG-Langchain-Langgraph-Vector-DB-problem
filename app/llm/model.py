from langchain_openai import ChatOpenAI
from app.config.constant import MODEL_NAME, MAX_TOKENS, TEMPERATURE

def get_llm():
    """
    Centralized LLM provider.
    All OpenAI access should go through this function.
    """

    llm = ChatOpenAI(
        model = MODEL_NAME,
        max_tokens = MAX_TOKENS,
        temperature = TEMPERATURE,
        # streaming = True, # it will give response in streaming
    )

    return llm