# AI Marketing & CRM Agent

An autonomous AI agent that handles marketing automation, CRM, and customer communication using advanced language models.

## 🤖 What is This?

Instead of manually managing marketing campaigns, this AI agent:
- **Understands your goals** through natural language conversation
- **Creates campaigns autonomously** with AI-generated content
- **Optimizes performance** automatically without human intervention
- **Handles customer interactions** intelligently
- **Makes data-driven decisions** to grow your business

## ✨ Key Features

### 1. Conversational Interface
Chat with the agent like a marketing expert:
```
You: "I need to promote my new fitness coaching program"

Agent: "I'll create a complete campaign for you. Let me ask a few questions..."
[Agent creates landing page, email sequence, SMS campaign automatically]
```

### 2. Autonomous Campaign Creation
- AI generates email copy, subject lines, SMS messages
- Creates landing pages with compelling copy
- Sets up multi-channel campaigns
- Schedules optimal send times

### 3. Intelligent Lead Management
- Auto-scores leads based on behavior
- Personalizes communication for each contact
- Predicts conversion likelihood
- Recommends next best actions

### 4. Content Generation
- Email campaigns with personalized copy
- Landing pages optimized for conversion
- SMS messages that engage
- A/B test variations automatically

### 5. Autonomous Optimization
- Monitors campaign performance 24/7
- Pauses underperforming campaigns
- Scales successful campaigns
- Adjusts targeting and content
- Reports insights proactively

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- OpenAI API key
- PostgreSQL (optional for production)

### Installation

1. **Clone and navigate**:
   ```bash
   cd "/Users/ravikumar/Desktop/meta API/AI-Marketing-Agent"
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

5. **Run the agent**:
   ```bash
   python main.py
   ```

6. **Access the API**:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs

## 💬 Usage Examples

### Example 1: Create a Campaign
```bash
curl -X POST http://localhost:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Create an email campaign to promote my Black Friday sale"
  }'
```

**Agent Response**:
```json
{
  "response": "I'll create a Black Friday email campaign for you. Here's what I'm setting up:

1. **Email Subject Lines** (A/B test):
   - 'Black Friday: 50% Off Everything! 🎉'
   - 'Your Exclusive Black Friday Deal Inside'

2. **Email Content**: 
   - Compelling copy highlighting your best deals
   - Urgency-driven CTAs
   - Mobile-optimized design

3. **Target Audience**: All active contacts
4. **Send Schedule**: November 24th, 9 AM (optimal time)
5. **Follow-up**: Automated reminder 24 hours before sale ends

Campaign created! Would you like me to generate the landing page too?"
}
```

### Example 2: Analyze Performance
```bash
curl -X POST http://localhost:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How are my campaigns performing?"
  }'
```

**Agent Response**:
```json
{
  "response": "Here's your campaign performance analysis:

📊 **Overall Performance**:
- Total campaigns: 5 active
- Average open rate: 32.5% (↑ 8% from last month)
- Average click rate: 8.2% (industry avg: 6.5%)
- Total conversions: 127
- Revenue generated: $12,450

🎯 **Top Performer**:
Campaign: 'Summer Sale Email'
- Open rate: 45.2%
- Click rate: 12.8%
- Conversion rate: 3.4%
- Revenue: $5,200

⚠️ **Needs Attention**:
Campaign: 'Newsletter #12'
- Open rate: 18.3% (below target)
- Recommendation: I'll pause this and create a new version with better subject lines

Would you like me to optimize the underperforming campaigns?"
}
```

### Example 3: Generate Content
```bash
curl -X POST http://localhost:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Write a welcome email for new customers"
  }'
```

**Agent Response**: Generates personalized welcome email with subject line, body, and CTAs.

## 🛠️ API Endpoints

### Chat with Agent
```
POST /api/agent/chat
```
Send a message to the agent and get intelligent responses.

### Get Conversation History
```
GET /api/agent/history
```
Retrieve your conversation history with the agent.

### Run Autonomous Optimization
```
POST /api/agent/optimize
```
Trigger autonomous optimization of all campaigns.

### WebSocket Chat
```
WS /api/agent/ws/{user_id}
```
Real-time chat with the agent via WebSocket.

## 🧠 How It Works

### Architecture
```
User Message
    ↓
LangChain Agent (GPT-4)
    ↓
Tool Selection & Execution
    ├─ Create Contact
    ├─ Send Email
    ├─ Generate Content
    ├─ Analyze Performance
    └─ Schedule Appointment
    ↓
Response Generation
    ↓
User Receives Result
```

### AI Components
- **LLM**: OpenAI GPT-4 for reasoning and decision-making
- **Vector Store**: Chroma for long-term memory
- **Embeddings**: OpenAI embeddings for semantic search
- **Agent Framework**: LangChain for tool orchestration

## 🎯 Agent Capabilities

The agent can:
- ✅ Create and manage contacts
- ✅ Send personalized emails
- ✅ Send SMS messages
- ✅ Create marketing campaigns
- ✅ Generate email content
- ✅ Generate landing page copy
- ✅ Analyze campaign performance
- ✅ Schedule appointments
- ✅ Optimize campaigns autonomously
- ✅ Provide strategic recommendations

## 🔧 Configuration

Key environment variables in `.env`:

```env
# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview

# Agent Settings
AGENT_TEMPERATURE=0.7
ENABLE_AUTONOMOUS_MODE=True
AUTO_OPTIMIZE_CAMPAIGNS=True

# Communication (optional)
SENDGRID_API_KEY=...
TWILIO_ACCOUNT_SID=...
```

## 📊 Autonomous Mode

When enabled, the agent:
1. **Monitors** all campaigns 24/7
2. **Analyzes** performance metrics
3. **Identifies** optimization opportunities
4. **Takes action** automatically:
   - Pauses underperforming campaigns
   - Scales successful campaigns
   - Generates new content variations
   - Adjusts targeting
5. **Reports** results proactively

## 🚀 Next Steps

1. **Add your OpenAI API key** to `.env`
2. **Start the agent**: `python main.py`
3. **Chat with the agent** via API or WebSocket
4. **Let it work autonomously** to grow your business

## 📝 Example Conversations

**Marketing Strategy**:
```
You: "I want to increase my email list"
Agent: "I'll create a lead magnet campaign. What's your target audience?"
You: "Small business owners"
Agent: "Perfect! I'm creating:
- Landing page: 'Free Marketing Checklist for Small Businesses'
- Email sequence: 5-part nurture campaign
- Facebook ad copy
- Thank you page with upsell
Campaign ready to launch!"
```

**Performance Insights**:
```
You: "Why is my open rate low?"
Agent: "I analyzed your recent campaigns. Issues found:
1. Subject lines too long (avg 68 chars, should be <50)
2. Sending at 3 PM (your audience opens most at 9 AM)
3. 'No-reply' sender name (use personal name)

I'll fix these in your next campaign. Want me to resend to non-openers?"
```

## 🎉 Benefits

- **Save Time**: Agent handles routine marketing tasks
- **Better Results**: AI optimization beats manual testing
- **24/7 Operation**: Never miss an opportunity
- **Scalable**: Handle unlimited campaigns
- **Data-Driven**: Every decision backed by analytics
- **Always Learning**: Improves with every interaction

---

**Status**: Core Agent Complete ✅  
**Ready for**: Production use with OpenAI API key

Start chatting with your AI marketing agent today! 🚀
