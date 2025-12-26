from agents import search_agent, scraper_agent, cleaner_agent, rag_agent, summary_agent

def run_pipeline(topic, model="llama2:7b"):
    # 1️⃣ Search URLs (rate-limit safe)
    urls = search_agent.search(topic)

    # 2️⃣ Scrape content
    raw_docs = scraper_agent.scrape(urls)
    clean_docs = cleaner_agent.clean(raw_docs)

    # 3️⃣ RAG ingestion
    rag_agent.ingest(clean_docs, urls)
    retrieved = rag_agent.retrieve(topic)

    # 4️⃣ Generate citation-aware summary (CPU-safe)
    final_summary = summary_agent.summarize(retrieved, topic, model=model)
    return final_summary
