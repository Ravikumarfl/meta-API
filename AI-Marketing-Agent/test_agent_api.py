#!/usr/bin/env python3
"""
Test script for AI Marketing Agent API
Run this to test the agent's capabilities
"""

import requests
import json
from typing import Dict

# API Configuration
BASE_URL = "http://localhost:8002"
API_ENDPOINT = f"{BASE_URL}/api/agent/chat"


def test_agent(message: str) -> Dict:
    """Send a message to the agent and get response."""
    try:
        response = requests.post(
            API_ENDPOINT,
            json={"message": message},
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def print_response(response: Dict):
    """Pretty print the agent's response."""
    print("\n" + "="*80)
    if "error" in response:
        print(f"❌ ERROR: {response['error']}")
    elif response.get("success"):
        print("✅ SUCCESS")
        print(f"\n{response.get('response', 'No response')}")
        if response.get("intermediate_steps"):
            print(f"\n📝 Steps taken: {len(response['intermediate_steps'])}")
    else:
        print("❌ FAILED")
        print(f"\n{response.get('response', 'No response')}")
    print("="*80 + "\n")


def main():
    """Run test scenarios."""
    print("\n🤖 AI Marketing Agent - API Test Suite\n")
    
    # Test 1: Basic greeting
    print("Test 1: Basic Greeting")
    response = test_agent("Hello! What can you help me with?")
    print_response(response)
    
    # Test 2: Campaign creation request
    print("Test 2: Campaign Creation Request")
    response = test_agent(
        "Create a Facebook ad campaign for https://vibrantlifespa.com/"
    )
    print_response(response)
    
    # Test 3: Ask about capabilities
    print("Test 3: Agent Capabilities")
    response = test_agent("What are your capabilities?")
    print_response(response)
    
    # Test 4: Marketing strategy question
    print("Test 4: Marketing Strategy")
    response = test_agent(
        "What's the best strategy to promote a fitness coaching program?"
    )
    print_response(response)
    
    print("\n✨ Test suite completed!\n")


if __name__ == "__main__":
    main()
