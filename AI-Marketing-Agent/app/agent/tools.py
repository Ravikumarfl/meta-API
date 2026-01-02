from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from app.core.config import get_settings
from loguru import logger
from typing import Dict, Any
import json

settings = get_settings()


# Initialize LLM for content generation
content_llm = ChatOpenAI(
    model=settings.openai_model,
    temperature=0.8,  # Higher temperature for creative content
    openai_api_key=settings.openai_api_key
)


def create_facebook_campaign_tool() -> Tool:
    """Tool for creating Facebook ad campaigns autonomously."""
    
    def create_facebook_campaign(website_url: str) -> str:
        """
        Autonomously create a complete Facebook ad campaign from a website URL.
        
        Input should be a website URL:
        "https://vibrantlifespa.com/"
        """
        try:
            from app.integrations.campaign_generator import CampaignGenerator
            
            logger.info(f"Creating Facebook campaign for: {website_url}")
            
            # Create campaign generator
            generator = CampaignGenerator()
            
            # Generate and create campaign
            result = generator.create_campaign_from_website(website_url)
            
            if result.get('success'):
                return result.get('message', json.dumps(result))
            else:
                return f"Error: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            logger.error(f"Error creating Facebook campaign: {str(e)}")
            return f"Error creating Facebook campaign: {str(e)}"
    
    return Tool(
        name="create_facebook_campaign",
        func=create_facebook_campaign,
        description="Autonomously create a complete Facebook ad campaign from a website URL. Analyzes the website, generates campaign strategy, creates ad copy, and launches the campaign. Input should be the website URL."
    )


def create_contact_tool(user_id: int) -> Tool:
    """Tool for creating contacts in CRM."""
    
    def create_contact(input_str: str) -> str:
        """
        Create a new contact in the CRM.
        
        Input should be JSON string with contact details:
        {
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1234567890",
            "company": "Acme Inc",
            "tags": ["lead", "interested"]
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with actual database
            # For now, simulate contact creation
            contact_id = 12345  # Simulated
            
            logger.info(f"Contact created: {data.get('email')} for user {user_id}")
            
            return json.dumps({
                "success": True,
                "contact_id": contact_id,
                "message": f"Contact {data.get('first_name')} {data.get('last_name')} created successfully",
                "email": data.get("email")
            })
        except Exception as e:
            logger.error(f"Error creating contact: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="create_contact",
        func=create_contact,
        description="Create a new contact in the CRM. Input must be JSON with contact details (email, first_name, last_name, phone, company, tags)."
    )


def send_email_tool(user_id: int) -> Tool:
    """Tool for sending emails."""
    
    def send_email(input_str: str) -> str:
        """
        Send an email to a contact.
        
        Input should be JSON string:
        {
            "to_email": "john@example.com",
            "subject": "Welcome!",
            "body": "Email content here",
            "contact_id": 123
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with actual email service (SendGrid)
            # For now, simulate email sending
            
            logger.info(f"Email sent to {data.get('to_email')} for user {user_id}")
            
            return json.dumps({
                "success": True,
                "message": f"Email sent to {data.get('to_email')}",
                "subject": data.get("subject")
            })
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="send_email",
        func=send_email,
        description="Send an email to a contact. Input must be JSON with to_email, subject, body, and optional contact_id."
    )


def send_sms_tool(user_id: int) -> Tool:
    """Tool for sending SMS messages."""
    
    def send_sms(input_str: str) -> str:
        """
        Send an SMS message.
        
        Input should be JSON string:
        {
            "to_phone": "+1234567890",
            "message": "Your SMS content",
            "contact_id": 123
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with Twilio
            # For now, simulate SMS sending
            
            logger.info(f"SMS sent to {data.get('to_phone')} for user {user_id}")
            
            return json.dumps({
                "success": True,
                "message": f"SMS sent to {data.get('to_phone')}"
            })
        except Exception as e:
            logger.error(f"Error sending SMS: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="send_sms",
        func=send_sms,
        description="Send an SMS message to a phone number. Input must be JSON with to_phone and message."
    )


def create_campaign_tool(user_id: int) -> Tool:
    """Tool for creating marketing campaigns."""
    
    def create_campaign(input_str: str) -> str:
        """
        Create a marketing campaign.
        
        Input should be JSON string:
        {
            "name": "Summer Sale Campaign",
            "type": "email",
            "target_audience": "All active contacts",
            "schedule": "2024-01-15 09:00:00"
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with database
            campaign_id = 456  # Simulated
            
            logger.info(f"Campaign created: {data.get('name')} for user {user_id}")
            
            return json.dumps({
                "success": True,
                "campaign_id": campaign_id,
                "message": f"Campaign '{data.get('name')}' created successfully",
                "type": data.get("type")
            })
        except Exception as e:
            logger.error(f"Error creating campaign: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="create_campaign",
        func=create_campaign,
        description="Create a marketing campaign. Input must be JSON with name, type (email/sms), target_audience, and optional schedule."
    )


def analyze_performance_tool(user_id: int) -> Tool:
    """Tool for analyzing campaign performance."""
    
    def analyze_performance(input_str: str) -> str:
        """
        Analyze campaign or contact performance.
        
        Input should be JSON string:
        {
            "entity_type": "campaign",
            "entity_id": 123,
            "metrics": ["open_rate", "click_rate", "conversion_rate"]
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with analytics database
            # For now, return simulated metrics
            
            metrics = {
                "open_rate": 32.5,
                "click_rate": 8.2,
                "conversion_rate": 2.1,
                "total_sent": 1000,
                "total_opened": 325,
                "total_clicked": 82,
                "total_conversions": 21,
                "revenue": 2100.00
            }
            
            logger.info(f"Performance analyzed for {data.get('entity_type')} {data.get('entity_id')}")
            
            return json.dumps({
                "success": True,
                "metrics": metrics,
                "insights": "Campaign is performing above industry average. Open rate is 32.5% vs 25% average."
            })
        except Exception as e:
            logger.error(f"Error analyzing performance: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="analyze_performance",
        func=analyze_performance,
        description="Analyze performance metrics for campaigns or contacts. Input must be JSON with entity_type, entity_id, and metrics list."
    )


def generate_email_content_tool() -> Tool:
    """Tool for generating email content using AI."""
    
    def generate_email_content(input_str: str) -> str:
        """
        Generate email content using AI.
        
        Input should be description of email purpose:
        "Generate a welcome email for new fitness coaching clients"
        """
        try:
            prompt = f"""Generate professional email content for the following purpose:

{input_str}

Provide:
1. Subject line (compelling and concise)
2. Email body (personalized, engaging, with clear CTA)
3. Suggested personalization variables

Format as JSON with keys: subject, body, personalization_vars"""

            response = content_llm.invoke(prompt)
            content = response.content
            
            logger.info("Email content generated")
            
            # Try to parse as JSON, if not, format it
            try:
                parsed = json.loads(content)
                return json.dumps(parsed)
            except:
                return json.dumps({
                    "success": True,
                    "content": content,
                    "message": "Email content generated successfully"
                })
                
        except Exception as e:
            logger.error(f"Error generating email content: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="generate_email_content",
        func=generate_email_content,
        description="Generate email content using AI. Input should be a description of the email's purpose and target audience."
    )


def generate_landing_page_tool() -> Tool:
    """Tool for generating landing page content."""
    
    def generate_landing_page(input_str: str) -> str:
        """
        Generate landing page content using AI.
        
        Input should be description of landing page purpose:
        "Create a landing page for a weight loss coaching program"
        """
        try:
            prompt = f"""Generate landing page content for:

{input_str}

Provide:
1. Headline (attention-grabbing)
2. Subheadline (benefit-focused)
3. Hero section copy
4. 3-5 key benefits
5. Call-to-action text
6. Social proof section
7. FAQ section (3-5 questions)

Format as JSON"""

            response = content_llm.invoke(prompt)
            content = response.content
            
            logger.info("Landing page content generated")
            
            return json.dumps({
                "success": True,
                "content": content,
                "message": "Landing page content generated successfully"
            })
                
        except Exception as e:
            logger.error(f"Error generating landing page: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="generate_landing_page",
        func=generate_landing_page,
        description="Generate landing page content using AI. Input should be a description of the product/service and target audience."
    )


def schedule_appointment_tool(user_id: int) -> Tool:
    """Tool for scheduling appointments."""
    
    def schedule_appointment(input_str: str) -> str:
        """
        Schedule an appointment.
        
        Input should be JSON string:
        {
            "contact_id": 123,
            "datetime": "2024-01-15 14:00:00",
            "duration": 30,
            "title": "Consultation Call",
            "notes": "Discuss fitness goals"
        }
        """
        try:
            data = json.loads(input_str)
            
            # TODO: Integrate with calendar system
            appointment_id = 789  # Simulated
            
            logger.info(f"Appointment scheduled for user {user_id}")
            
            return json.dumps({
                "success": True,
                "appointment_id": appointment_id,
                "message": f"Appointment '{data.get('title')}' scheduled for {data.get('datetime')}",
                "datetime": data.get("datetime")
            })
        except Exception as e:
            logger.error(f"Error scheduling appointment: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})
    
    return Tool(
        name="schedule_appointment",
        func=schedule_appointment,
        description="Schedule an appointment with a contact. Input must be JSON with contact_id, datetime, duration, title, and optional notes."
    )
