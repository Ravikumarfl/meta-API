"""CrewAI task definitions for marketing automation."""

from crewai import Task
from typing import List


def create_strategy_task(agent, website_url: str) -> Task:
    """
    Create the strategy development task.
    
    Args:
        agent: The marketing strategist agent
        website_url: URL of the business website to analyze
    """
    return Task(
        description=f'''Analyze the business website at {website_url} and create a comprehensive marketing strategy for a Facebook ad campaign.

Your analysis should include:
1. Business Overview
   - Business name and type
   - Core services/products
   - Unique value propositions
   - Brand tone and positioning

2. Target Audience
   - Demographics (age range, location, gender)
   - Interests and behaviors
   - Pain points and motivations
   - Customer personas

3. Campaign Strategy
   - Campaign objective (awareness, traffic, conversions)
   - Key messaging themes
   - Competitive advantages to highlight
   - Budget recommendations

4. Success Metrics
   - Expected KPIs
   - Target performance benchmarks

Provide a detailed, actionable strategy that the content creator and campaign manager can use.''',
        agent=agent,
        expected_output='A comprehensive marketing strategy document with target audience, messaging themes, and campaign recommendations'
    )


def create_content_task(agent, context: List[Task]) -> Task:
    """
    Create the content creation task.
    
    Args:
        agent: The content creator agent
        context: Previous tasks (strategy task)
    """
    return Task(
        description='''Based on the marketing strategy, create 3 compelling Facebook ad copy variations.

For each variation, provide:
1. Headline (max 40 characters)
   - Attention-grabbing
   - Benefit-focused
   - Aligned with brand tone

2. Primary Text (max 125 characters)
   - Clear value proposition
   - Emotional appeal
   - Urgency or social proof

3. Call-to-Action
   - Action-oriented
   - Specific and clear
   - Appropriate for campaign objective

Requirements:
- Each variation should have a different angle or hook
- Use persuasive language that resonates with the target audience
- Incorporate key messaging themes from the strategy
- Ensure copy is concise and impactful

Format your response as JSON with this structure:
{
  "variations": [
    {
      "headline": "...",
      "text": "...",
      "cta": "..."
    }
  ]
}''',
        agent=agent,
        context=context,
        expected_output='3 ad copy variations in JSON format with headline, text, and CTA for each'
    )


def create_campaign_task(agent, context: List[Task], website_url: str) -> Task:
    """
    Create the campaign execution task.
    
    Args:
        agent: The campaign manager agent
        context: Previous tasks (strategy and content tasks)
        website_url: URL for the campaign
    """
    return Task(
        description=f'''Execute the Facebook ad campaign creation using the strategy and content provided.

Campaign Details:
- Website URL: {website_url}
- Use the targeting parameters from the strategy
- Use the ad copy variations from the content creator
- Set appropriate budget and duration

Your task:
1. Review the strategy and content
2. Prepare campaign structure:
   - Campaign name
   - Objective
   - Budget allocation
   - Targeting parameters
   - Ad creative specifications

3. Execute campaign creation using the create_facebook_campaign tool
4. Verify campaign setup
5. Provide campaign summary

Ensure all technical details are correct and the campaign is ready to launch.''',
        agent=agent,
        context=context,
        expected_output='Campaign creation confirmation with campaign ID, setup details, and next steps'
    )
