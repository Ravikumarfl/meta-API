"""CrewAI tools for marketing automation."""

from crewai_tools import tool
from loguru import logger


@tool("Create Facebook Campaign")
def create_facebook_campaign_tool(website_url: str) -> str:
    """
    Create a Facebook ad campaign from a website URL.
    
    This tool analyzes the website, generates campaign strategy,
    creates ad copy, and launches the campaign automatically.
    
    Args:
        website_url: The business website URL (e.g., https://vibrantlifespa.com/)
        
    Returns:
        Campaign creation result with details
    """
    try:
        from app.integrations.campaign_generator import CampaignGenerator
        
        logger.info(f"Creating Facebook campaign for: {website_url}")
        
        generator = CampaignGenerator()
        result = generator.create_campaign_from_website(website_url)
        
        if result.get('success'):
            return result.get('message', 'Campaign created successfully')
        else:
            return f"Error creating campaign: {result.get('error', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"Error in create_facebook_campaign_tool: {str(e)}")
        return f"Failed to create campaign: {str(e)}"


@tool("Analyze Website")
def analyze_website_tool(website_url: str) -> str:
    """
    Analyze a business website to extract key information.
    
    Args:
        website_url: The website URL to analyze
        
    Returns:
        Business information including name, services, location, target audience
    """
    try:
        from app.integrations.website_analyzer import WebsiteAnalyzer
        
        logger.info(f"Analyzing website: {website_url}")
        
        analyzer = WebsiteAnalyzer(website_url)
        business_info = analyzer.analyze()
        
        # Format the response
        result = f"""Business Analysis:
        
Name: {business_info['name']}
Description: {business_info['description']}
Services: {', '.join(business_info['services'][:5])}
Location: {business_info['location']}
Brand Tone: {business_info['brand_tone']}
Key Benefits: {', '.join(business_info['key_benefits'])}
Target Audience:
  - Age: {business_info['target_audience']['age_min']}-{business_info['target_audience']['age_max']}
  - Interests: {', '.join(business_info['target_audience']['interests'][:5])}
"""
        
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing website: {str(e)}")
        return f"Failed to analyze website: {str(e)}"
