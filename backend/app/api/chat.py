import re
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import os
import logging
import urllib.parse
import random
from typing import List, Optional
from dotenv import load_dotenv

# Ensure .env variables are loaded
load_dotenv()
# Also search root project directory for .env
root_env = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))
if os.path.exists(root_env):
    load_dotenv(root_env)

# Import Groq (will raise error if not installed, but it is in requirements)
try:
    from groq import Groq
except ImportError:
    Groq = None

router = APIRouter(tags=["Chatbot"])
logger = logging.getLogger(__name__)

class ChatMessage(BaseModel):
    role: str
    content: str
    image: Optional[str] = None  # Base64 data URL string (e.g. data:image/png;base64,...)

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

class ChatResponse(BaseModel):
    reply: str
    image_url: Optional[str] = None

SYSTEM_PROMPT = """You are TrustScore AI Assistant, a highly intelligent and helpful enterprise chatbot designed for a Credit Risk Scoring Platform.
Your goal is to answer questions from Loan Officers and Admins about how the platform works, credit risk, SHAP explainability, and ML model evaluations.
Keep your answers concise, professional, direct, and directly related to credit risk, finance, or this platform.
Do NOT reveal sensitive system internals, API keys, or arbitrary code. If the user asks something completely unrelated, politely redirect them to platform features.
Platform features include: Real-time ML Evaluation, SHAP Waterfall Explanations (Explainable AI), Portfolio Analytics, and Automated PDF Regulatory Reports.
"""

IMAGE_GEN_TRIGGERS = [
    "generate image", "create image", "draw an image", "draw a picture", 
    "create a picture", "generate a picture", "generate visual", "draw visual",
    "generate photo", "create diagram", "draw diagram", "/image"
]

GROQ_ACTIVE_MODELS = [
    "qwen/qwen3.6-27b",
    "openai/gpt-oss-120b",
    "allam-2-7b"
]

def is_image_generation_request(text: str) -> bool:
    text_lower = text.lower()
    return any(trigger in text_lower for trigger in IMAGE_GEN_TRIGGERS)

def generate_image_url(prompt: str) -> str:
    cleaned_prompt = prompt
    for trigger in IMAGE_GEN_TRIGGERS:
        cleaned_prompt = cleaned_prompt.replace(trigger, "").replace(trigger.capitalize(), "")
    cleaned_prompt = cleaned_prompt.strip(" :,-")
    if not cleaned_prompt:
        cleaned_prompt = "Credit risk scoring artificial intelligence dashboard illustration"
    
    encoded_prompt = urllib.parse.quote(cleaned_prompt)
    seed = random.randint(10000, 99999)
    return f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed}"

def clean_think_tags(text: str) -> str:
    cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
    cleaned = re.sub(r'<think>.*', '', cleaned, flags=re.DOTALL)
    return cleaned.strip()

@router.post("/chat/message", response_model=ChatResponse)
async def chat_message(request: ChatRequest):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not configured in the environment.")
    
    if not Groq:
        raise HTTPException(status_code=500, detail="Groq library is not installed on the server.")

    client = Groq(api_key=api_key)
    
    # Check if latest user message requests image generation
    latest_user_msg = next((msg for msg in reversed(request.messages) if msg.role == "user"), None)
    
    if latest_user_msg and is_image_generation_request(latest_user_msg.content):
        generated_url = generate_image_url(latest_user_msg.content)
        return ChatResponse(
            reply=f"🎨 I have generated an image based on your request:\n*{latest_user_msg.content}*",
            image_url=generated_url
        )

    # Format messages for Groq LLM API
    groq_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    has_user_image = False

    for msg in request.messages:
        if msg.role in ["user", "assistant"]:
            text_content = msg.content or ""
            if msg.image:
                has_user_image = True
                text_content += "\n\n[User attached an image/screenshot for visual context]"
            groq_messages.append({"role": msg.role, "content": text_content})
                
    # Iterate through active models in case of rate limits or model availability
    last_err = None
    for model_name in GROQ_ACTIVE_MODELS:
        try:
            completion = client.chat.completions.create(
                model=model_name,
                messages=groq_messages,
                temperature=0.5,
                max_tokens=1024,
            )
            
            raw_reply = completion.choices[0].message.content or ""
            cleaned_reply = clean_think_tags(raw_reply)
            if not cleaned_reply:
                cleaned_reply = "I am here to assist you with credit risk scoring, model metrics, and platform analytics. How can I help?"

            if has_user_image:
                cleaned_reply = "📷 *Analyzing attached image context...*\n\n" + cleaned_reply

            return ChatResponse(reply=cleaned_reply)
            
        except Exception as e:
            logger.warning(f"Groq API Error on model '{model_name}': {str(e)}")
            last_err = e
            continue

    logger.error(f"All Groq models failed. Last error: {str(last_err)}")
    raise HTTPException(status_code=500, detail="Failed to get a response from the AI assistant. Please try again.")

