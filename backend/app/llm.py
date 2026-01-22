import json
import google.generativeai as genai
from typing import Dict, Any
from .config import GOOGLE_API_KEY, APP_DEBUG

LLM_UNAVAILABLE_MSG = "LLM unavailable. Ensure GOOGLE_API_KEY is set and network is available."

PROMPT_PATH = __file__.replace("llm.py", "prompts/quiz_prompt.md")

def load_prompt() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()

def _mock_response() -> Dict[str, Any]:
    return {
        "quiz": [
            {
                "question": "Sample question based on the article content.",
                "options": {"A": "Opt A", "B": "Opt B", "C": "Opt C", "D": "Opt D"},
                "answer": "A",
                "explanation": "Because ... (Section: Intro)",
                "difficulty": "easy",
            }
        ]
        "related_topics": ["Related topic 1", "Related topic 2"],
    }

def generate_quiz_llm(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Generates a quiz using Google Generative AI direct SDK."""
    prompt_template = load_prompt()
    try:
        if not GOOGLE_API_KEY:
            if APP_DEBUG:
                return _mock_response()
            raise RuntimeError(LLM_UNAVAILABLE_MSG)

        # Configure Gemini
        genai.configure(api_key=GOOGLE_API_KEY)
        
        # Use gemini-2.5-flash - confirmed available via genai.list_models()
        model = genai.GenerativeModel('gemini-2.5-flash')

        # Format the prompt
        formatted_prompt = prompt_template.format(
            article_title=payload.get("article_title", "Unknown"),
            summary=payload.get("summary", ""),
            sections=json.dumps(payload.get("sections", []), indent=2),
            key_entities=json.dumps(payload.get("key_entities", {}), indent=2)
        )
        
        # Determine generation config
        generation_config = genai.types.GenerationConfig(
            temperature=0.1
        )

        print(f"DEBUG: Generating content with model gemini-2.5-flash...")
        response = model.generate_content(formatted_prompt, generation_config=generation_config)
        
        text = response.text
        
        # Advanced JSON extraction
        text = text.strip()
        
        # Handle markdown code blocks
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        
        # Fallback: Extract everything between the first { and last }
        if "{" in text and "}" in text:
            first = text.find("{")
            last = text.rfind("}")
            text = text[first:last+1]
            
        data = json.loads(text)
        
        # Validation
        if not isinstance(data, dict) or "quiz" not in data:
            raise ValueError("Invalid LLM JSON structure (missing 'quiz')")
            
        return data

    except Exception as e:
        # Log error to file
        with open("error_log.txt", "a") as f:
            f.write(f"LLM Error: {str(e)}\n")
            
        if APP_DEBUG:
            print(f"LLM Error (falling back to mock): {e}")
            return _mock_response()
        raise
