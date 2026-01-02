#!/usr/bin/env python3
"""
Simple test script to demonstrate the AI Marketing Agent.
This script simulates conversations with the agent.
"""

import asyncio
from app.agent.core import MarketingAgent
from loguru import logger
import sys

# Configure logger
logger.remove()
logger.add(sys.stdout, level="INFO")


async def test_agent():
    """Test the AI Marketing Agent with various scenarios."""
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║        AI Marketing Agent - Demo                         ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Create agent instance (user_id=1 for demo)
    agent = MarketingAgent(user_id=1)
    
    # Test scenarios
    scenarios = [
        {
            "title": "Campaign Creation",
            "message": "I want to create an email campaign to promote my new fitness coaching program for women aged 25-45"
        },
        {
            "title": "Content Generation",
            "message": "Generate a welcome email for new customers who just signed up for my coaching program"
        },
        {
            "title": "Performance Analysis",
            "message": "Analyze the performance of my recent campaigns and tell me what's working"
        },
        {
            "title": "Lead Management",
            "message": "Create a new contact: Sarah Johnson, email sarah@example.com, interested in weight loss coaching"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*60}")
        print(f"  Scenario {i}: {scenario['title']}")
        print(f"{'='*60}\n")
        
        print(f"💬 You: {scenario['message']}\n")
        
        # Process message
        result = await agent.process_message(scenario['message'])
        
        if result["success"]:
            print(f"🤖 Agent: {result['response']}\n")
            
            # Show tools used
            if result.get("intermediate_steps"):
                print("🛠️  Tools Used:")
                for step in result["intermediate_steps"]:
                    if hasattr(step, 'tool'):
                        print(f"   - {step.tool}")
        else:
            print(f"❌ Error: {result.get('error')}\n")
        
        # Wait a bit between scenarios
        if i < len(scenarios):
            await asyncio.sleep(2)
    
    print(f"\n{'='*60}")
    print("  Demo Complete!")
    print(f"{'='*60}\n")
    
    # Show conversation history
    print("📜 Conversation History:")
    history = agent.get_conversation_history()
    for msg in history[-4:]:  # Show last 4 messages
        role = "You" if msg["role"] == "user" else "Agent"
        content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
        print(f"   {role}: {content}")


async def interactive_mode():
    """Interactive chat mode with the agent."""
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     AI Marketing Agent - Interactive Mode                ║
    ║                                                          ║
    ║  Chat with your AI marketing assistant!                  ║
    ║  Type 'exit' to quit, 'clear' to reset conversation     ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    agent = MarketingAgent(user_id=1)
    
    while True:
        try:
            # Get user input
            user_input = input("\n💬 You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'exit':
                print("\n👋 Goodbye!")
                break
            
            if user_input.lower() == 'clear':
                agent.clear_memory()
                print("\n🔄 Conversation cleared!")
                continue
            
            # Process message
            print("\n🤖 Agent: ", end="", flush=True)
            result = await agent.process_message(user_input)
            
            if result["success"]:
                print(result['response'])
            else:
                print(f"Error: {result.get('error')}")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")


async def main():
    """Main function."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        await interactive_mode()
    else:
        await test_agent()


if __name__ == "__main__":
    # Check if OpenAI API key is set
    from app.core.config import get_settings
    settings = get_settings()
    
    if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
        print("""
        ⚠️  OpenAI API Key Not Configured!
        
        Please set your OpenAI API key in the .env file:
        
        1. Copy .env.example to .env
        2. Add your OpenAI API key: OPENAI_API_KEY=sk-...
        3. Run this script again
        
        Get your API key from: https://platform.openai.com/api-keys
        """)
        sys.exit(1)
    
    # Run the demo
    asyncio.run(main())
