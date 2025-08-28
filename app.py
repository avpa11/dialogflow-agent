from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import uuid
import os
from google.cloud.dialogflowcx_v3 import SessionsClient, AgentsClient
from google.cloud.dialogflowcx_v3.types import session as session_types
import json
from config import Config

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# Enable CORS for all routes
CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)

# Validate configuration on startup
try:
    Config.validate_config()
except ValueError as e:
    print(f"Configuration Error: {e}")
    print("Please set the required environment variables or update your .env file.")

def get_agent_path():
    """Get the full agent path for Dialogflow CX."""
    return Config.get_agent_path()

def detect_intent_text(agent_path, session_id, text, language_code):
    """Detect intent for a single text input."""
    session_path = f"{agent_path}/sessions/{session_id}"
    
    # Set up client options for regional endpoints
    client_options = None
    agent_components = AgentsClient.parse_agent_path(agent_path)
    location_id = agent_components["location"]
    
    if location_id != "global":
        api_endpoint = f"{location_id}-dialogflow.googleapis.com:443"
        client_options = {"api_endpoint": api_endpoint}
    
    session_client = SessionsClient(client_options=client_options)
    
    # Create the text input
    text_input = session_types.TextInput(text=text)
    query_input = session_types.QueryInput(text=text_input, language_code=language_code)
    
    # Create the request
    request = session_types.DetectIntentRequest(
        session=session_path, 
        query_input=query_input
    )
    
    # Get the response
    response = session_client.detect_intent(request=request)
    
    return response

@app.route('/')
def index():
    """Main chat interface."""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages and return Dialogflow CX response."""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get session ID from request or create new one
        # Check if session ID is provided in the request (frontend sends it)
        request_session_id = data.get('session_id')
        
        if request_session_id:
            # Use the session ID from frontend
            session_id = request_session_id
            # Store it in Flask session for consistency
            session['session_id'] = session_id
        else:
            # Get from Flask session or create new
            session_id = session.get('session_id')
            if not session_id:
                session_id = str(uuid.uuid4())
                session['session_id'] = session_id
        
        # Get agent path
        agent_path = get_agent_path()
        
        # Detect intent
        response = detect_intent_text(agent_path, session_id, user_message, Config.LANGUAGE_CODE)
        
        # Extract response messages
        response_messages = []
        for msg in response.query_result.response_messages:
            if hasattr(msg, 'text') and hasattr(msg.text, 'text'):
                response_messages.extend(msg.text.text)
        
        response_text = ' '.join(response_messages) if response_messages else "I'm sorry, I didn't understand that."
        
        # Get intent information
        intent_info = {
            'name': response.query_result.intent.display_name if response.query_result.intent else None,
            'confidence': response.query_result.intent_detection_confidence if hasattr(response.query_result, 'intent_detection_confidence') else None
        }
        
        return jsonify({
            'response': response_text,
            'intent': intent_info,
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': f'Error processing request: {str(e)}'}), 500

@app.route('/config')
def config():
    """Return current configuration (for debugging)."""
    return jsonify({
        'project_id': Config.PROJECT_ID,
        'location_id': Config.LOCATION_ID,
        'agent_id': Config.AGENT_ID,
        'language_code': Config.LANGUAGE_CODE,
        'agent_path': get_agent_path()
    })

@app.route('/reset_session', methods=['POST'])
def reset_session():
    """Reset the current session."""
    new_session_id = str(uuid.uuid4())
    session['session_id'] = new_session_id
    return jsonify({
        'message': 'Session reset successfully',
        'session_id': new_session_id
    })

if __name__ == '__main__':
    # Get port from environment variable (for App Engine)
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=True, host='0.0.0.0', port=port) 