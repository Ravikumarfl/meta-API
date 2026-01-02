"""
CrewAI agents for automated ad creation.
"""
from crewai import Agent, Task, Crew
from langchain_core.language_models.llms import LLM
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
from loguru import logger
from typing import Dict, Any, Optional, List
import requests
from bs4 import BeautifulSoup
import os


class OllamaLLM(LLM):
    """Custom Ollama LLM wrapper."""
    
    model: str = "llama3.2:3b"
    # Allow environment variable override, default to localhost for local testing
    base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    @property
    def _llm_type(self) -> str:
        return "ollama"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """Call Ollama API."""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            logger.error(f"Ollama API error: {str(e)}")
            return f"Error calling Ollama: {str(e)}"



class AdCreationCrew:
    """CrewAI-based ad creation system."""
    
    def __init__(self, ollama_model: str = "llama3.2:3b"):
        """Initialize the crew with local LLM."""
        self.llm = OllamaLLM(model=ollama_model)
        logger.info(f"Initialized AdCreationCrew with model: {ollama_model}")
    
    def create_agents(self):
        """Create specialized agents for ad creation."""
        
        # Website Analyzer Agent
        self.website_analyzer = Agent(
            role='Website Analyzer',
            goal='Extract and analyze website content to understand the business',
            backstory='Expert at analyzing websites and extracting key information about products, services, and target audience.',
            llm=self.llm,
            verbose=True
        )
        
        # Ad Copywriter Agent
        self.copywriter = Agent(
            role='Ad Copywriter',
            goal='Create compelling ad copy that converts',
            backstory='Creative copywriter specialized in Meta ads with proven track record of high-converting campaigns.',
            llm=self.llm,
            verbose=True
        )
        
        # Image Prompt Creator Agent
        self.image_prompter = Agent(
            role='Image Prompt Creator',
            goal='Generate detailed prompts for AI image generation',
            backstory='Expert at creating detailed, effective prompts for AI image generation that align with brand messaging.',
            llm=self.llm,
            verbose=True
        )
        
        # Campaign Manager Agent
        self.campaign_manager = Agent(
            role='Campaign Manager',
            goal='Configure and optimize Meta ad campaigns',
            backstory='Experienced Meta ads campaign manager who knows how to set up campaigns for maximum ROI.',
            llm=self.llm,
            verbose=True
        )
        
        logger.info("Created all CrewAI agents")
    
    def analyze_website(self, url: str) -> Dict[str, Any]:
        """Analyze website and extract comprehensive information."""
        try:
            # Fetch website content
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('title')
            title_text = title.get_text().strip() if title else url
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = meta_desc.get('content').strip() if meta_desc else ""
            
            # Extract all headings (h1, h2, h3)
            headings = []
            for tag in ['h1', 'h2', 'h3']:
                for heading in soup.find_all(tag):
                    text = heading.get_text().strip()
                    if text and len(text) > 3:
                        headings.append(text)
            
            # Extract main content from paragraphs
            paragraphs = []
            for p in soup.find_all('p'):
                text = p.get_text().strip()
                if text and len(text) > 20:  # Only meaningful paragraphs
                    paragraphs.append(text)
            
            # Extract key features/benefits (often in lists)
            features = []
            for ul in soup.find_all(['ul', 'ol']):
                for li in ul.find_all('li'):
                    text = li.get_text().strip()
                    if text and len(text) > 10 and len(text) < 200:
                        features.append(text)
            
            # Extract keywords from meta tags
            keywords = []
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                keywords = [k.strip() for k in meta_keywords.get('content', '').split(',')]
            
            # Combine content intelligently
            main_content = ' '.join(paragraphs[:10])  # First 10 paragraphs
            key_features = ' | '.join(features[:5])  # Top 5 features
            main_headings = ' - '.join(headings[:5])  # Top 5 headings
            
            website_info = {
                'url': url,
                'title': title_text,
                'description': description,
                'headings': main_headings,
                'content_sample': main_content[:1000],  # Increased from 500
                'key_features': key_features,
                'keywords': ', '.join(keywords[:10]) if keywords else '',
                'total_paragraphs': len(paragraphs),
                'total_features': len(features)
            }
            
            logger.info(f"Analyzed website: {url} - Found {len(paragraphs)} paragraphs, {len(features)} features")
            return website_info
            
        except Exception as e:
            logger.error(f"Error analyzing website: {str(e)}")
            return {
                'url': url,
                'title': url,
                'description': '',
                'headings': '',
                'content_sample': '',
                'key_features': '',
                'keywords': ''
            }
    
    async def create_ad_campaign(self, website_url: str, style: str = "default") -> Dict[str, Any]:
        """
        Create a complete ad campaign using a simplified approach.
        
        Args:
            website_url: URL of the website to create ads for
            style: Ad style ('default', 'med_spa_educational')
            
        Returns:
            Dictionary with campaign details
        """
        try:
            # Step 1: Analyze website
            logger.info(f"Step 1: Analyzing website: {website_url}")
            website_info = self.analyze_website(website_url)
            
            # Step 2: Generate ad content with a single LLM call (faster)
            logger.info(f"Step 2: Generating ad content for style: {style}")
            
            if style == "med_spa_educational":
                # Ensure variety by randomly selecting a specific treatment focus
                import random
                topics = [
                    "CoolSculpting (Fat Reduction)",
                    "Emsculpt (Muscle Building)",
                    "Botox & Dysport (Wrinkle Relaxers)", 
                    "Dermal Fillers (Volume Restoration)",
                    "Vivace RF Microneedling (Skin Tightening)",
                    "Laser Hair Removal",
                    "Chemical Peels (Skin Rejuvenation)",
                    "Bio-Identical Hormone Replacement Therapy (Wellness)",
                    "Lip Fillers (Enhancement)"
                ]
                selected_topic = random.choice(topics)
                logger.info(f"Selected ad topic: {selected_topic}")

                prompt = f"""You are an expert Medical Spa copywriter specializing in educational, scientific, and trust-building ads for aesthetic treatments. Your goal is to replicate the "Vibrant Life" voice: authoritative yet warm, science-backed, and deeply educational.
                
WEBSITE ANALYSIS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Brand: {website_info['title']}
Description: {website_info['description']}
Key Features: {website_info.get('key_features', 'N/A')}
Content Sample:
{website_info['content_sample'][:800]}

YOUR TASK:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Create a HIGH-QUALITY EDUCATIONAL social media ad specifically about: **{selected_topic}**.
It must not sound like a generic "sales" ad. It should read like a helpful, scientific post from a medical expert explaining THIS specific treatment.

STYLE GUIDE (Strict Adherence Required):
1.  **Headline**: Must be an educational hook or a "Did you know?" style question.
2.  **Primary Text Structure**:
    *   **The Hook**: Start with a fascinating fact or question about the body/skin.
    *   **The Educate**: Explain the TREATMENT mechanism scientifically. Use terms like "collagen production," "micro-injury," "cellular regeneration," "growth factors." Explain *why* it works.
    *   **The Benefits**: Use a bulleted list with emojis (✅, ✨, 🌿) for readability.
    *   **The Vibe**: "Works with your body, not against it." "Restore from within."
    *   **Hashtags**: End with 3-5 relevant tags (e.g., #VibrantLife #NaturalResults #MedSpa).
3.  **Length**: Long-form. Do not be brief. We need 3-4 paragraphs minimum.

REFERENCE EXAMPLE (Match this tone):
"PRFM (Platelet-Rich Fibrin Matrix) isn't just a facial—it's bio-regeneration. ✨
Unlike standard PRP, PRFM creates a scaffold that keeps your platelets active for days, not hours, releasing growth factors continuously. This leads to:
✅ 3x more collagen stimulation
✅ Significant reduction in under-eye hollows
✅ Thicker, healthier hair growth
Because it's 100% autologous (from your body), it's a clean, natural option with powerful results."

REQUIREMENTS:
1. Campaign Name: Treatment-focused (e.g., "PRFM Regeneration")
2. Headline: Educational hook
3. Primary Text: Detailed, scientific, with emojis and hashtags.
4. CTA: MUST BE "BOOK_NOW" (Book Appointment).

Format your response EXACTLY as:
Campaign: [name]
Headline: [headline]
Text: [text]
CTA: [cta]"""
                
                image_prompt_text = f"Professional photo inside a luxury medical spa, female aesthetician in blue scrubs smiling warmly, soft ambient lighting, elegant interior with 'Vibrant Life' atmosphere, high quality commercial photography, 4k, photorealistic"

            else:
                # Default Prompt
                prompt = f"""You are an expert Meta ads copywriter with 10+ years of experience.

WEBSITE ANALYSIS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Brand: {website_info['title']}
Description: {website_info['description']}
Key Features: {website_info.get('key_features', 'N/A')}

YOUR TASK:
Create a high-converting ad using AIDA framework.
- Focus on benefits.
- Use strong verbs.
- Create urgency.

Format:
Campaign: [name]
Headline: [headline]
Text: [text]
CTA: [cta]"""
                image_prompt_text = f"Professional marketing image for {website_info['title']}, high quality, commercial photography"

            try:
                response = requests.post(
                    f"{self.llm.base_url}/api/generate",
                    json={
                        "model": self.llm.model,
                        "prompt": prompt,
                        "stream": False
                    },
                    timeout=30
                )
                response.raise_for_status()
                ad_content = response.json().get("response", "")
                logger.info(f"Generated ad content: {ad_content[:100]}...")
            except Exception as e:
                logger.warning(f"LLM generation failed: {str(e)}, using fallback")
                if style == "med_spa_educational":
                     ad_content = f"""Campaign: {website_info['title']} - Education
Headline: The Science of Beauty
Text: Discover how our advanced treatments use your body's natural healing power to rejuvenate your skin and hair.
CTA: Book Consultation"""
                else:
                    ad_content = f"""Campaign: {website_info['title']} - Promo
Headline: Experience {website_info['title']}
Text: The best services for you. Book your appointment today!
CTA: Book Now"""

            # Parse the response
            campaign_data = {
                'website_url': website_url,
                'website_title': website_info['title'],
                'ad_copy': ad_content,
                'image_prompt': image_prompt_text,
                'campaign_config': 'OUTCOME_TRAFFIC, $10/day, 18+',
                'generated_with': f'style_{style}'
            }
            
            logger.info("Ad content generated successfully")
            return campaign_data
            
        except Exception as e:
            logger.error(f"Error in create_ad_campaign: {str(e)}")
            raise
