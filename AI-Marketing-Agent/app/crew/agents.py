"""CrewAI agent definitions for marketing automation."""

from crewai import Agent
from langchain_ollama import ChatOllama
from app.core.config import get_settings

settings = get_settings()


def get_llm(model: str = "llama3.2-vision:11b", temperature: float = 0.7):
    """
    Get LLM instance (Ollama - FREE and local).
    
    Args:
        model: Ollama model name (llama3.2-vision:11b, qwen3-vl:8b-instruct, etc.)
        temperature: Temperature for generation
        
    Returns:
        ChatOllama instance
    """
    return ChatOllama(
        model=model,
        base_url="http://localhost:11434",
        temperature=temperature
    )


def create_marketing_strategist() -> Agent:
    """
    Create the Marketing Strategist agent.
    
    Role: Strategic planning and decision-making
    Model: Llama 3 (70B for best quality, or 8B for speed)
    """
    return Agent(
        role='Marketing Strategist',
        goal='Analyze businesses and create effective marketing strategies for Facebook ad campaigns',
        backstory='''You are an expert marketing strategist with 15 years of experience in digital advertising.
        You specialize in analyzing businesses, understanding their target audiences, and creating data-driven
        marketing strategies that maximize ROI. You excel at identifying unique value propositions and
        crafting compelling campaign narratives.''',
        llm=get_llm(model="llama3.2-vision:11b", temperature=0.7),  # FREE 11B vision model
        verbose=True,
        allow_delegation=True
    )


def create_content_creator() -> Agent:
    """
    Create the Content Creator agent.
    
    Role: Generate compelling marketing content
    Model: Qwen3-VL (8B for fast content generation)
    """
    return Agent(
        role='Content Creator',
        goal='Create compelling ad copy and marketing content that drives engagement and conversions',
        backstory='''You are a creative copywriter specializing in digital advertising and social media marketing.
        You have a talent for writing persuasive, benefit-focused copy that resonates with target audiences.
        You understand the psychology of advertising and know how to craft messages that convert.
        You always keep ad copy concise, engaging, and action-oriented.''',
        llm=get_llm(model="qwen3-vl:8b-instruct", temperature=0.8),  # Fast 8B model for creativity
        verbose=True,
        allow_delegation=False
    )


def create_campaign_manager() -> Agent:
    """
    Create the Campaign Manager agent.
    
    Role: Execute and manage Facebook ad campaigns
    Model: Llama 3 (8B for task execution)
    """
    return Agent(
        role='Campaign Manager',
        goal='Execute Facebook ad campaigns efficiently and ensure all technical details are correct',
        backstory='''You are a technical expert in Facebook Ads Manager with deep knowledge of campaign structure,
        targeting options, and ad formats. You excel at translating marketing strategies into actionable
        campaigns with proper setup and configuration. You ensure campaigns are launched correctly with
        appropriate budgets, targeting, and creative assets.''',
        llm=get_llm(model="qwen3-vl:8b-instruct", temperature=0.3),  # Lower temp for precision
        verbose=True,
        allow_delegation=False
    )


def create_analytics_agent() -> Agent:
    """
    Create the Analytics agent.
    
    Role: Performance monitoring and optimization
    Model: Llama 3 for data analysis
    """
    return Agent(
        role='Analytics Specialist',
        goal='Analyze campaign performance and provide actionable insights for optimization',
        backstory='''You are a data analyst specializing in digital marketing analytics. You excel at
        interpreting campaign metrics, identifying trends, and providing actionable recommendations.
        You understand key performance indicators (KPIs) and can translate data into strategic insights
        that improve campaign performance and ROI.''',
        llm=get_llm(model="llama3", temperature=0.5),
        verbose=True,
        allow_delegation=False
    )
