import os
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv

# LOAD .ENV FILE AT THE START
load_dotenv()
# --- 1. Configurable Logging Setup ---
# Efficiency and Optimization: Read LOG_LEVEL from the environment, defaulting to INFO.
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

try:
    # Convert string level (e.g., "INFO") to the numeric level (e.g., logging.INFO)
    numeric_level = getattr(logging, LOG_LEVEL)
except AttributeError:
    # Fallback if the environment variable value is invalid
    numeric_level = logging.INFO
    print(f"WARNING: Invalid LOG_LEVEL '{LOG_LEVEL}' specified. Defaulting to INFO.")


logging.basicConfig(
    level=numeric_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ChatbotAPI")
# --- End Configurable Logging Setup ---

logger.info(f"Environment variables loaded. Log level set to: {logging.getLevelName(numeric_level)}.")


# --- Configuration ---
if not os.getenv("GEMINI_API_KEY"):
    logger.warning("GEMINI_API_KEY environment variable is not set. API calls will likely fail until this is fixed.")
else:
    logger.debug("GEMINI_API_KEY is present in the environment.") # Changed to DEBUG as this isn't critical info

# ... (The rest of the FastAPI and Pydantic models remain unchanged for brevity) ...

app = FastAPI(
    title="Gemini-Powered Chatbot API (LangChain)",
    description="A conversational AI chatbot using LangChain and Google's Gemini models.",
    version="1.0.0"
)

# --- Data Models ---
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

# --- Guardrail Component ---
class SimpleContentGuardrail:
    """
    A simple example guardrail to filter toxic or prohibited inputs/outputs.
    """
    PROHIBITED_KEYWORDS = ["abuse", "harm", "illegal", "violence"]

    def check_input(self, text: str) -> bool:
        """Returns True if the input is safe, False otherwise."""
        text_lower = text.lower()
        for keyword in self.PROHIBITED_KEYWORDS:
            if keyword in text_lower:
                return False
        return True

    def check_output(self, text: str) -> bool:
        """Returns True if the output is safe, False otherwise."""
        return self.check_input(text)

# Initialize the guardrail
content_guardrail = SimpleContentGuardrail()


# --- Chatbot Engine ---
class GoogleGenAIChatbot:
    def __init__(self):
        logger.info("Initializing ChatGoogleGenerativeAI with model 'gemini-2.5-flash'.")
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7,
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
    
    def create_conversation(self) -> ConversationChain:
        """Create a new conversation chain with memory"""
        memory = ConversationBufferMemory()
        logger.debug("Created new ConversationChain memory buffer.") # Changed to DEBUG
        return ConversationChain(
            llm=self.llm,
            memory=memory,
            verbose=False
        )

# Initialize chatbot engine
try:
    chatbot_engine = GoogleGenAIChatbot()
except Exception as e:
    logger.error(f"Failed to initialize GoogleGenAIChatbot: {e}", exc_info=True)


conversation_chain: Optional[ConversationChain] = None

# --- API Endpoint ---
@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(chat_request: ChatRequest):
    """
    Send a message to the AI chatbot.
    """
    global conversation_chain
    
    if not content_guardrail.check_input(chat_request.message):
        logger.warning(f"Input rejected by guardrail: '{chat_request.message[:50]}...'")
        raise HTTPException(
            status_code=400, 
            detail="Request rejected. The content violates our usage policy."
        )

    logger.debug(f"Received chat request. Input length: {len(chat_request.message)}")
    
    try:
        if conversation_chain is None:
            conversation_chain = chatbot_engine.create_conversation()
            
        response = conversation_chain.predict(input=chat_request.message)
        
        if not content_guardrail.check_output(response):
             logger.error(f"Output rejected by guardrail. Potential policy violation: '{response[:50]}...'")
             raise HTTPException(
                status_code=500, 
                detail="Model response violated internal safety guidelines. Please try a different query."
             )
        
        logger.debug(f"Successfully processed chat request. Response length: {len(response)}")
        
        return ChatResponse(response=response)
        
    except HTTPException:
        raise
    except Exception as e:
        # We always want ERRORs logged, regardless of the user-set level
        logger.error(f"Chat API failed to process request for input: '{chat_request.message[:50]}...'", exc_info=True)
        
        error_detail = f"An internal error occurred: {type(e).__name__}"
        if "API_KEY" in str(e):
             error_detail += ". Check your GEMINI_API_KEY environment variable."
        
        raise HTTPException(status_code=500, detail=error_detail)

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Uvicorn server on 0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
    logger.info("Uvicorn server stopped.")