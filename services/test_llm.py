from services.llm_service import generate

prompt = """Write a short research summary about Agentic AI frameworks.""".strip()

print(generate(prompt))
