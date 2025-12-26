from flask import Blueprint, render_template, request, jsonify
from agents.planner_agent import PlannerAgent
from config.settings import OLLAMA_MODEL
from utils.logger import setup_logger

logger = setup_logger(__name__)

research_bp = Blueprint("research", __name__)

@research_bp.route("/", methods=["GET"])
def home():
    """Render the home page."""
    try:
        return render_template("index.html")
    except Exception as e:
        logger.error(f"Error rendering home page: {e}")
        return jsonify({"error": "Failed to load page"}), 500



@research_bp.route("/api/research", methods=["POST"])
def research():
    """
    Process a research request.
    
    Expected JSON data:
        topic (str): Research topic
    
    Returns:
        JSON response with summary, urls, and detailed stats
    """
    try:
        # Get and validate topic from JSON
        data = request.get_json()
        topic = data.get("topic", "").strip() if data else ""
        
        if not topic:
            logger.warning("Research request received without topic")
            return jsonify({"error": "No topic provided. Please enter a research topic."}), 400
        
        # Validate topic length
        if len(topic) > 500:
            logger.warning(f"Topic too long: {len(topic)} characters")
            return jsonify({"error": "Topic is too long. Please keep it under 500 characters."}), 400
        
        logger.info(f"Research request received for topic: {topic}")
        
        # Initialize planner and run pipeline
        planner = PlannerAgent(model=OLLAMA_MODEL)
        results = planner.run(topic)
        
        # Extract results with detailed stats
        summary = results.get("step_5_summary", "Summary not generated")
        urls = results.get("step_1_urls", [])
        scraped_docs = results.get("step_2_scraped", [])
        cleaned_docs = results.get("step_3_cleaned", [])
        chunks = results.get("step_4_chunks", [])
        
        # Calculate statistics
        websites_found = len(urls)
        websites_scraped = len([doc for doc in scraped_docs if doc and len(doc) > 200])
        documents_cleaned = len(cleaned_docs)
        chunks_created = len(chunks) if isinstance(chunks, list) else 0
        execution_time = results.get("execution_time", 0)
        
        # Check if there was an ACTUAL error (not None or empty string)
        error_value = results.get("error")
        if error_value and error_value != "":
            logger.error(f"Pipeline error: {error_value}")
            return jsonify({
                "error": error_value,
                "summary": summary,
                "urls": urls,
                "stats": {
                    "websites_found": websites_found,
                    "websites_scraped": websites_scraped,
                    "documents_cleaned": documents_cleaned,
                    "chunks_created": chunks_created,
                    "execution_time": execution_time
                }
            }), 500
        
        # Success response with comprehensive stats
        logger.info(f"Research completed successfully: {websites_found} URLs, {websites_scraped} scraped, {chunks_created} chunks")
        return jsonify({
            "success": True,
            "summary": summary,
            "urls": urls,
            "stats": {
                "websites_found": websites_found,
                "websites_scraped": websites_scraped,
                "websites_failed": websites_found - websites_scraped,
                "documents_cleaned": documents_cleaned,
                "chunks_created": chunks_created,
                "execution_time": execution_time
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Unexpected error in research endpoint: {e}", exc_info=True)
        return jsonify({
            "error": f"An unexpected error occurred: {str(e)}",
            "summary": "Failed to generate research summary. Please try again.",
            "urls": [],
            "stats": {
                "websites_found": 0,
                "websites_scraped": 0,
                "documents_cleaned": 0,
                "chunks_created": 0,
                "execution_time": 0
            }
        }), 500


@research_bp.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    try:
        from services.llm_service import ollama_service
        
        if ollama_service is None:
            return jsonify({"status": "unhealthy", "message": "Ollama service not initialized"}), 503
        
        if not ollama_service.check_connection():
            return jsonify({"status": "unhealthy", "message": "Cannot connect to Ollama"}), 503
        
        return jsonify({"status": "healthy", "message": "All systems operational"}), 200
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({"status": "unhealthy", "message": str(e)}), 503
