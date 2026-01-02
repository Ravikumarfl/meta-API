"""Website analyzer to extract business information for campaign creation."""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from loguru import logger


class WebsiteAnalyzer:
    """Analyzes websites to extract business information for marketing campaigns."""
    
    def __init__(self, url: str):
        self.url = url
        self.soup = None
        self.business_info = {}
    
    def analyze(self) -> Dict:
        """
        Analyze website and extract all relevant business information.
        
        Returns:
            Dictionary containing business details
        """
        try:
            # Fetch website content
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            self.soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract information
            self.business_info = {
                'name': self._extract_business_name(),
                'description': self._extract_description(),
                'services': self._extract_services(),
                'location': self._extract_location(),
                'target_audience': self._infer_target_audience(),
                'brand_tone': self._analyze_brand_tone(),
                'key_benefits': self._extract_key_benefits(),
                'cta': self._extract_cta(),
                'images': self._extract_images(),
            }
            
            logger.info(f"Successfully analyzed website: {self.url}")
            return self.business_info
            
        except Exception as e:
            logger.error(f"Error analyzing website {self.url}: {str(e)}")
            return self._get_default_info()
    
    def _extract_business_name(self) -> str:
        """Extract business name from website."""
        # Try meta tags first
        og_title = self.soup.find('meta', property='og:site_name')
        if og_title:
            return og_title.get('content', '')
        
        # Try title tag
        title = self.soup.find('title')
        if title:
            return title.text.split('|')[0].strip()
        
        # Try h1
        h1 = self.soup.find('h1')
        if h1:
            return h1.text.strip()
        
        return "Business"
    
    def _extract_description(self) -> str:
        """Extract business description."""
        # Try meta description
        meta_desc = self.soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '')
        
        # Try OG description
        og_desc = self.soup.find('meta', property='og:description')
        if og_desc:
            return og_desc.get('content', '')
        
        # Try first paragraph
        p = self.soup.find('p')
        if p:
            return p.text.strip()[:200]
        
        return "Professional services"
    
    def _extract_services(self) -> List[str]:
        """Extract list of services offered."""
        services = []
        
        # Look for service keywords in headers
        headers = self.soup.find_all(['h2', 'h3', 'h4'])
        service_keywords = ['service', 'treatment', 'offer', 'solution', 'product']
        
        for header in headers:
            text = header.text.lower()
            if any(keyword in text for keyword in service_keywords):
                # Get next sibling list items
                next_elem = header.find_next_sibling()
                if next_elem and next_elem.name == 'ul':
                    items = next_elem.find_all('li')
                    services.extend([item.text.strip() for item in items[:5]])
        
        # If no services found, extract from links
        if not services:
            links = self.soup.find_all('a', href=True)
            for link in links[:10]:
                text = link.text.strip()
                if len(text) > 5 and len(text) < 50:
                    services.append(text)
        
        return services[:8] if services else ["Professional Services"]
    
    def _extract_location(self) -> str:
        """Extract business location."""
        # Look for address or location info
        address_elem = self.soup.find(string=lambda text: text and ('TX' in text or 'Texas' in text))
        if address_elem:
            return address_elem.strip()
        
        # Check meta tags
        for meta in self.soup.find_all('meta'):
            content = meta.get('content', '')
            if 'TX' in content or 'Texas' in content:
                return content
        
        return "Local Area"
    
    def _infer_target_audience(self) -> Dict:
        """Infer target audience based on content."""
        content = self.soup.get_text().lower()
        
        # Default audience
        audience = {
            'age_min': 25,
            'age_max': 55,
            'genders': ['all'],
            'interests': []
        }
        
        # Detect interests based on keywords
        if 'spa' in content or 'wellness' in content:
            audience['interests'] = ['Wellness', 'Spa', 'Self-care', 'Health & wellness']
        if 'beauty' in content or 'cosmetic' in content:
            audience['interests'].extend(['Beauty', 'Cosmetics'])
        if 'medical' in content or 'med' in content:
            audience['interests'].append('Medical services')
        
        return audience
    
    def _analyze_brand_tone(self) -> str:
        """Analyze brand tone from content."""
        content = self.soup.get_text().lower()
        
        if 'luxury' in content or 'premium' in content:
            return "luxury"
        elif 'professional' in content or 'expert' in content:
            return "professional"
        elif 'friendly' in content or 'welcoming' in content:
            return "friendly"
        else:
            return "professional"
    
    def _extract_key_benefits(self) -> List[str]:
        """Extract key benefits or value propositions."""
        benefits = []
        
        # Look for benefit keywords
        benefit_keywords = ['benefit', 'why choose', 'advantage', 'value', 'difference']
        headers = self.soup.find_all(['h2', 'h3'])
        
        for header in headers:
            text = header.text.lower()
            if any(keyword in text for keyword in benefit_keywords):
                next_elem = header.find_next_sibling()
                if next_elem:
                    benefits.append(next_elem.text.strip()[:100])
        
        return benefits[:3] if benefits else ["Quality Service", "Expert Care", "Proven Results"]
    
    def _extract_cta(self) -> str:
        """Extract primary call-to-action."""
        # Look for common CTA buttons
        cta_keywords = ['book', 'schedule', 'contact', 'get started', 'learn more']
        
        buttons = self.soup.find_all(['a', 'button'])
        for button in buttons:
            text = button.text.lower().strip()
            if any(keyword in text for keyword in cta_keywords):
                return button.text.strip()
        
        return "Learn More"
    
    def _extract_images(self) -> List[str]:
        """Extract relevant images for ad creative."""
        images = []
        
        # Get images with alt text or in main content
        img_tags = self.soup.find_all('img', src=True)
        for img in img_tags[:5]:
            src = img.get('src', '')
            if src and not any(skip in src.lower() for skip in ['logo', 'icon', 'avatar']):
                # Make absolute URL
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    from urllib.parse import urljoin
                    src = urljoin(self.url, src)
                images.append(src)
        
        return images
    
    def _get_default_info(self) -> Dict:
        """Return default business info if analysis fails."""
        return {
            'name': "Business",
            'description': "Professional services",
            'services': ["Professional Services"],
            'location': "Local Area",
            'target_audience': {
                'age_min': 25,
                'age_max': 55,
                'genders': ['all'],
                'interests': ['Business services']
            },
            'brand_tone': "professional",
            'key_benefits': ["Quality Service", "Expert Care"],
            'cta': "Learn More",
            'images': []
        }
