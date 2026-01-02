from openai import AsyncOpenAI
from app.core.config import get_settings
from loguru import logger
from typing import List, Dict, Any, Optional
import json

settings = get_settings()


class MarketingAgent:
    """Core AI Marketing Agent with autonomous capabilities."""
    
    def __init__(self, user_id: int, conversation_id: Optional[str] = None):
        self.user_id = user_id
        self.conversation_id = conversation_id
        self.settings = settings
        self.conversation_history = []
        
        # Initialize OpenAI client
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        
        logger.info(f"Marketing Agent initialized for user {user_id}")
    
    async def process_message(self, message: str) -> Dict[str, Any]:
        """
        Process a user message and return agent response.
        
        Args:
            message: User's input message
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            logger.info(f"Processing message for user {self.user_id}: {message[:100]}...")
            
            # Check if user is asking to create a Facebook campaign
            message_lower = message.lower()
            if any(keyword in message_lower for keyword in ['facebook campaign', 'facebook ad', 'fb campaign', 'fb ad', 'meta ad']):
                # Extract URL from message
                import re
                url_pattern = r'https?://[^\s]+'
                urls = re.findall(url_pattern, message)
                
                if urls:
                    logger.info(f"Detected Facebook campaign request for URL: {urls[0]}")
                    
                    # Use campaign generator directly (no CrewAI needed)
                    from app.integrations.campaign_generator import CampaignGenerator
                    
                    generator = CampaignGenerator()
                    result = generator.create_campaign_from_website(urls[0])
                    
                    response_text = result.get('message', 'Campaign creation completed!')
                    
                    # Store in history
                    self.conversation_history.append({"role": "user", "content": message})
                    self.conversation_history.append({"role": "assistant", "content": response_text})
                    
                    return {
                        "success": True,
                        "response": response_text,
                        "conversation_id": self.conversation_id
                    }
                else:
                    # Ask for URL
                    response_text = "I'd be happy to create a Facebook ad campaign for you! Please provide the website URL for the business you want to advertise. For example: 'Create a Facebook campaign for https://vibrantlifespa.com/'"
                    
                    self.conversation_history.append({"role": "user", "content": message})
                    self.conversation_history.append({"role": "assistant", "content": response_text})
                    
                    return {
                        "success": True,
                        "response": response_text,
                        "conversation_id": self.conversation_id
                    }
            
            # Build messages for Ollama
            messages = [
                {
                    "role": "system",
                    "content": """You are Fortyva AI Marketing - an expert AI Marketing and CRM Agent. You help businesses with:

**Core Capabilities:**
- Creating and managing marketing campaigns (email, SMS)
- **Creating Facebook ad campaigns automatically** (NEW!)
- Generating compelling marketing content
- Managing contacts and leads
- Analyzing campaign performance
- Scheduling appointments
- Providing strategic marketing advice

**Your Approach:**
- Ask clarifying questions when needed
- Be proactive with suggestions
- Provide actionable insights
- Explain your reasoning
- Focus on results and ROI

**Tools Available:**
- create_contact: Add new contacts to CRM
- send_email: Send personalized emails
- send_sms: Send SMS messages
- create_campaign: Create marketing campaigns
- analyze_performance: Analyze metrics and performance
- generate_email_content: Generate email copy with AI
- generate_landing_page: Create landing page content
- schedule_appointment: Book appointments
- **create_facebook_campaign: Automatically create Facebook ad campaigns from a website URL** (USE THIS!)

**IMPORTANT - Facebook Campaigns:**
When a user asks to create a Facebook ad campaign or mentions Facebook ads:
1. Use the create_facebook_campaign tool with the website URL
2. The tool will automatically:
   - Analyze the website
   - Generate campaign strategy
   - Create ad copy
   - Set targeting
   - Create the campaign via browser automation or API
3. DO NOT say you cannot create Facebook campaigns - YOU CAN!

Example:
User: "Create a Facebook campaign for https://vibrantlifespa.com/"
You: *Use create_facebook_campaign tool with the URL*

Be helpful, strategic, and results-oriented!"""
                }
            ]
            
            # Add conversation history
            for msg in self.conversation_history[-10:]:  # Last 10 messages
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Add current message
            messages.append({
                "role": "user",
                "content": message
            })
            
            # Get response from Ollama (FREE local model)
            from langchain_ollama import ChatOllama
            
            llm = ChatOllama(
                model="qwen3-vl:8b-instruct",  # Fast local model
                base_url="http://localhost:11434",
                temperature=0.7
            )
            
            # Convert messages to LangChain format
            from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
            
            lc_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    lc_messages.append(SystemMessage(content=msg["content"]))
                elif msg["role"] == "user":
                    lc_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    lc_messages.append(AIMessage(content=msg["content"]))
            
            # Get response
            response = llm.invoke(lc_messages)
            response_text = response.content
            
            # Store in history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": response_text})
            
            logger.info(f"Agent response generated for user {self.user_id}")
            
            return {
                "success": True,
                "response": response_text,
                "conversation_id": self.conversation_id
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": f"I apologize, but I encountered an error: {str(e)}. Please make sure Ollama is running (ollama serve)."
            }
    
    async def autonomous_optimize(self) -> Dict[str, Any]:
        """
        Autonomous optimization of campaigns and activities.
        """
        if not settings.enable_autonomous_mode:
            return {"message": "Autonomous mode is disabled"}
        
        try:
            logger.info(f"Running autonomous optimization for user {self.user_id}")
            
            analysis_prompt = """Analyze all active campaigns and provide:
1. Underperforming campaigns to pause
2. High-performing campaigns to scale
3. Content improvement suggestions
4. Budget recommendations
5. New campaign ideas

Provide specific, actionable recommendations."""
            
            response = await self.process_message(analysis_prompt)
            
            return {
                "success": True,
                "optimizations": response["response"]
            }
            
        except Exception as e:
            logger.error(f"Error in autonomous optimization: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.conversation_history
    
    def clear_memory(self):
        """Clear conversation memory."""
        self.conversation_history = []
        logger.info(f"Memory cleared for user {self.user_id}")


# Singleton pattern for agent instances
_agent_instances: Dict[int, MarketingAgent] = {}


def get_agent(user_id: int, conversation_id: Optional[str] = None) -> MarketingAgent:
    """Get or create agent instance for a user."""
    if user_id not in _agent_instances:
        _agent_instances[user_id] = MarketingAgent(user_id, conversation_id)
    return _agent_instances[user_id]


def clear_agent(user_id: int):
    """Clear agent instance for a user."""
    if user_id in _agent_instances:
        del _agent_instances[user_id]
