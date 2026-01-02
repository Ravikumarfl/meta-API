"""CrewAI crew orchestration for marketing automation."""

from crewai import Crew, Process
from typing import Dict
from loguru import logger

from app.crew.agents import (
    create_marketing_strategist,
    create_content_creator,
    create_campaign_manager
)
from app.crew.tasks import (
    create_strategy_task,
    create_content_task,
    create_campaign_task
)
from app.crew.tools import create_facebook_campaign_tool, analyze_website_tool


class MarketingCrew:
    """Orchestrates multiple AI agents to create Facebook ad campaigns."""
    
    def __init__(self):
        """Initialize the marketing crew with specialized agents."""
        self.strategist = create_marketing_strategist()
        self.content_creator = create_content_creator()
        self.campaign_manager = create_campaign_manager()
        
        # Add tools to campaign manager
        self.campaign_manager.tools = [
            create_facebook_campaign_tool,
            analyze_website_tool
        ]
        
        logger.info("Marketing Crew initialized with 3 agents")
    
    def create_campaign(self, website_url: str) -> Dict:
        """
        Create a Facebook ad campaign using the crew of agents.
        
        Args:
            website_url: URL of the business website
            
        Returns:
            Dictionary with campaign creation results
        """
        try:
            logger.info(f"Starting crew workflow for: {website_url}")
            
            # Create tasks
            strategy_task = create_strategy_task(self.strategist, website_url)
            content_task = create_content_task(self.content_creator, [strategy_task])
            campaign_task = create_campaign_task(
                self.campaign_manager,
                [strategy_task, content_task],
                website_url
            )
            
            # Create crew
            crew = Crew(
                agents=[self.strategist, self.content_creator, self.campaign_manager],
                tasks=[strategy_task, content_task, campaign_task],
                process=Process.sequential,  # Execute tasks in order
                verbose=True
            )
            
            # Execute the workflow
            logger.info("Executing crew workflow...")
            result = crew.kickoff()
            
            logger.info("Crew workflow completed successfully")
            
            return {
                'success': True,
                'result': str(result),
                'message': f"Campaign created successfully using multi-agent system!\n\n{result}"
            }
            
        except Exception as e:
            logger.error(f"Error in crew workflow: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to create campaign: {str(e)}"
            }
    
    def get_crew_info(self) -> Dict:
        """Get information about the crew members."""
        return {
            'agents': [
                {
                    'role': self.strategist.role,
                    'goal': self.strategist.goal
                },
                {
                    'role': self.content_creator.role,
                    'goal': self.content_creator.goal
                },
                {
                    'role': self.campaign_manager.role,
                    'goal': self.campaign_manager.goal
                }
            ],
            'process': 'Sequential',
            'description': 'Multi-agent system for automated Facebook campaign creation'
        }
