import json
from app.llm.model import get_llm
from app.prompts.tech_support_prompt import query_interpreter_prompt

def interpret_query(user_query: str) -> dict:
    llm = get_llm()

    prompt = query_interpreter_prompt.format(query = user_query)
    response = llm.invoke(prompt)

    try:
        data = json.loads(response.content)
        
        # check collection is exists or not
        if data.get("domain") not in {"tech_support_docs", "company_policy_docs"}:
            raise ValueError("Invalid domain")

        return data
    except Exception:
        return {
            "intent": "",
            "domain": "",
            "keywords": []
        }
