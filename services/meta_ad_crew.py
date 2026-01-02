"""
Multi-Agent Meta Ad Creation System using CrewAI.
3-agent professional team for automated ad creation.
"""
from crewai import Agent, Task, Crew, Process
from langchain_community.llms import Ollama
from typing import Dict, Any
from loguru import logger
import json


class MetaAdCrew:
    """Multi-agent system for creating Meta ads."""
    
    def __init__(self):
        # Initialize Ollama LLM
        self.llm = Ollama(
            model="llama3.2:3b",
            base_url="http://host.docker.internal:11434"
        )
        
        # Create agents
        self.market_researcher = self._create_market_researcher()
        self.creative_director = self._create_creative_director()
        self.campaign_manager = self._create_campaign_manager()
        
        logger.info("Multi-agent crew initialized")
    
    def _create_market_researcher(self) -> Agent:
        """Create Market Research Agent."""
        return Agent(
            role='Market Research Specialist',
            goal='Analyze website and market to find best ad opportunities',
            backstory='''You are an expert market researcher with 10+ years of experience 
            in digital advertising. You excel at analyzing websites, identifying target 
            audiences, and finding unique selling propositions that convert.''',
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_creative_director(self) -> Agent:
        """Create Creative Director Agent."""
        return Agent(
            role='Creative Copywriter & Ad Designer',
            goal='Create compelling ad copy that converts and drives engagement',
            backstory='''You are an award-winning copywriter specializing in Meta ads.
            You've created thousands of high-converting ads and know exactly what 
            headlines, copy, and CTAs work best. You use power words, urgency, and 
            social proof to maximize conversions.''',
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_campaign_manager(self) -> Agent:
        """Create Campaign Manager Agent."""
        return Agent(
            role='Meta Ads Campaign Manager',
            goal='Optimize campaign setup for maximum ROI and performance',
            backstory='''You are a Meta ads expert with over $10M in managed ad spend.
            You know exactly how to structure campaigns, set targeting parameters,
            and optimize for the best results. You create professional campaign 
            configurations that deliver results.''',
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def create_ad_campaign(self, website_url: str, website_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a complete ad campaign using the 3-agent crew.
        
        Args:
            website_url: URL of the website to create ads for
            website_data: Analyzed website data
            
        Returns:
            Complete ad campaign data with research, creative, and campaign config
        """
        logger.info(f"Starting multi-agent ad creation for: {website_url}")
        
        # Task 1: Market Research
        research_task = Task(
            description=f'''Analyze this website and create a comprehensive market research report.
            
            Website: {website_url}
            Title: {website_data.get('title', 'N/A')}
            Description: {website_data.get('description', 'N/A')}
            Key Features: {website_data.get('key_features', 'N/A')}
            Content: {website_data.get('content_sample', 'N/A')[:500]}
            
            Your analysis must include:
            1. Target Audience: Who is the ideal customer? (age, gender, interests)
            2. Unique Selling Points: What makes this product/service special?
            3. Pain Points: What problems does it solve?
            4. Market Positioning: How should we position this in ads?
            5. Key Messages: Top 3 messages that will resonate
            
            Be specific and actionable. Focus on what will make great ads.
            ''',
            agent=self.market_researcher,
            expected_output='Detailed market research report with target audience and key messages'
        )
        
        # Task 2: Creative Development
        creative_task = Task(
            description='''Based on the market research, create compelling Meta ad content.
            
            You MUST create:
            
            1. HEADLINES (5 variations, max 40 characters each):
               - Use power words (Free, New, Proven, Guaranteed, Limited)
               - Create urgency
               - Focus on benefits
               
            2. AD COPY (3 variations, max 125 characters each):
               - Include social proof or statistics
               - Highlight key benefit
               - Create FOMO (fear of missing out)
               
            3. CALLS-TO-ACTION (5 options):
               - Shop Now
               - Learn More
               - Get Started
               - Claim Offer
               - Sign Up Free
            
            4. VISUAL CONCEPT:
               - Main message for image
               - Color scheme suggestion
               - Key visual elements
            
            Format your response as JSON with these exact keys:
            {
                "headlines": ["headline1", "headline2", ...],
                "ad_copy": ["copy1", "copy2", "copy3"],
                "ctas": ["cta1", "cta2", ...],
                "visual_concept": {
                    "main_message": "...",
                    "colors": "...",
                    "elements": "..."
                }
            }
            ''',
            agent=self.creative_director,
            expected_output='JSON with 5 headlines, 3 ad copies, 5 CTAs, and visual concept',
            context=[research_task]
        )
        
        # Task 3: Campaign Configuration
        campaign_task = Task(
            description='''Create optimal Meta campaign configuration.
            
            Based on the research and creative, configure:
            
            1. TARGETING:
               - Age range (be specific, e.g., 25-45)
               - Gender (All, Male, Female)
               - Interests (list 5-10 relevant interests)
               - Behaviors (list 3-5 relevant behaviors)
               - Locations (countries/cities)
            
            2. CAMPAIGN STRUCTURE:
               - Campaign objective: OUTCOME_TRAFFIC
               - Budget: $10/day
               - Bid strategy: Lowest cost
               
            3. AD PLACEMENTS:
               - Facebook Feed
               - Instagram Feed
               - Facebook Stories
               - Instagram Stories
            
            4. A/B TESTING STRATEGY:
               - Which headlines to test
               - Which copy to test
               - Testing duration
            
            Format as JSON:
            {
                "targeting": {
                    "age_min": 25,
                    "age_max": 45,
                    "genders": [1, 2],
                    "interests": ["interest1", "interest2", ...],
                    "behaviors": ["behavior1", "behavior2", ...],
                    "locations": ["US", "CA", "UK"]
                },
                "campaign": {
                    "objective": "OUTCOME_TRAFFIC",
                    "daily_budget": 10,
                    "bid_strategy": "LOWEST_COST_WITHOUT_CAP"
                },
                "placements": ["feed", "story", "reels"],
                "ab_testing": {
                    "test_headlines": [0, 1, 2],
                    "test_copy": [0, 1],
                    "duration_days": 7
                }
            }
            ''',
            agent=self.campaign_manager,
            expected_output='JSON with complete campaign configuration',
            context=[research_task, creative_task]
        )
        
        # Create and run the crew
        crew = Crew(
            agents=[self.market_researcher, self.creative_director, self.campaign_manager],
            tasks=[research_task, creative_task, campaign_task],
            process=Process.sequential,
            verbose=True
        )
        
        # Execute the crew
        logger.info("Executing multi-agent crew...")
        result = crew.kickoff()
        
        # Parse results
        try:
            # Extract task outputs
            research_output = research_task.output.raw_output if hasattr(research_task.output, 'raw_output') else str(research_task.output)
            creative_output = creative_task.output.raw_output if hasattr(creative_task.output, 'raw_output') else str(creative_task.output)
            campaign_output = campaign_task.output.raw_output if hasattr(campaign_task.output, 'raw_output') else str(campaign_task.output)
            
            # Try to parse JSON from creative and campaign outputs
            creative_data = self._extract_json(creative_output)
            campaign_data = self._extract_json(campaign_output)
            
            return {
                'research': research_output,
                'creative': creative_data,
                'campaign': campaign_data,
                'raw_result': str(result)
            }
        except Exception as e:
            logger.error(f"Error parsing crew results: {str(e)}")
            return {
                'research': str(research_task.output),
                'creative': str(creative_task.output),
                'campaign': str(campaign_task.output),
                'error': str(e)
            }
    
    def _extract_json(self, text: str) -> Dict:
        """Extract JSON from text output."""
        try:
            # Try to find JSON in the text
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return {'raw': text}
        except:
            return {'raw': text}


# Singleton instance
_meta_ad_crew = None

def get_meta_ad_crew() -> MetaAdCrew:
    """Get or create the meta ad crew instance."""
    global _meta_ad_crew
    if _meta_ad_crew is None:
        _meta_ad_crew = MetaAdCrew()
    return _meta_ad_crew
