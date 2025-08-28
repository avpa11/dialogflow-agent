#!/usr/bin/env python3
"""
Test script to verify Dialogflow CX connection and configuration.
Run this script before starting the main application to ensure everything is set up correctly.
"""

import os
import sys
from google.cloud.dialogflowcx_v3 import SessionsClient, AgentsClient
from google.cloud.dialogflowcx_v3.types import session as session_types
import uuid

def test_configuration():
    """Test if all required environment variables are set."""
    print("🔧 Testing configuration...")
    
    required_vars = ['PROJECT_ID', 'LOCATION_ID', 'AGENT_ID']
    missing_vars = []
    
    for var in required_vars:
        value = os.environ.get(var)
        if not value or value in ['YOUR-PROJECT-ID', 'YOUR-LOCATION-ID', 'YOUR-AGENT-ID']:
            missing_vars.append(var)
        else:
            print(f"✅ {var}: {value}")
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file or environment.")
        return False
    
    print("✅ Configuration test passed!")
    return True

def test_authentication():
    """Test Google Cloud authentication."""
    print("\n🔐 Testing Google Cloud authentication...")
    
    try:
        # Try to create a client to test authentication
        client = SessionsClient()
        print("✅ Authentication test passed!")
        return True
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        print("Please run: gcloud auth application-default login")
        return False

def test_agent_connection():
    """Test connection to the Dialogflow CX agent."""
    print("\n🤖 Testing Dialogflow CX agent connection...")
    
    try:
        project_id = os.environ.get('PROJECT_ID')
        location_id = os.environ.get('LOCATION_ID')
        agent_id = os.environ.get('AGENT_ID')
        
        agent_path = f"projects/{project_id}/locations/{location_id}/agents/{agent_id}"
        
        # Test agent access
        agents_client = AgentsClient()
        agent = agents_client.get_agent(name=agent_path)
        print(f"✅ Agent found: {agent.display_name}")
        
        # Test session creation
        session_id = str(uuid.uuid4())
        session_path = f"{agent_path}/sessions/{session_id}"
        
        # Set up client options for regional endpoints
        client_options = None
        if location_id != "global":
            api_endpoint = f"{location_id}-dialogflow.googleapis.com:443"
            client_options = {"api_endpoint": api_endpoint}
        
        session_client = SessionsClient(client_options=client_options)
        
        # Test a simple message
        text_input = session_types.TextInput(text="Hello")
        query_input = session_types.QueryInput(text=text_input, language_code="en-us")
        request = session_types.DetectIntentRequest(
            session=session_path, 
            query_input=query_input
        )
        
        response = session_client.detect_intent(request=request)
        print("✅ Agent response test passed!")
        
        # Show response details
        if response.query_result.response_messages:
            response_text = " ".join([
                " ".join(msg.text.text) for msg in response.query_result.response_messages
            ])
            print(f"📝 Agent response: {response_text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Agent connection failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Dialogflow CX Connection Test")
    print("=" * 40)
    
    # Test configuration
    if not test_configuration():
        sys.exit(1)
    
    # Test authentication
    if not test_authentication():
        sys.exit(1)
    
    # Test agent connection
    if not test_agent_connection():
        sys.exit(1)
    
    print("\n🎉 All tests passed! Your Dialogflow CX setup is ready.")
    print("You can now run: python app.py")

if __name__ == "__main__":
    main() 