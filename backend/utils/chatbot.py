"""
Chatbot Utilities using Dialogflow.
Provides intent detection for the OrderX customer support chatbot.
"""
import os

# Try importing Dialogflow, handle missing dependency
try:
    from google.cloud import dialogflow
except ImportError:
    dialogflow = None

def detect_intent_texts(project_id, session_id, text, language_code='en-US'):
    """
    Returns the result of detect intent with texts as inputs.
    Using the same session_id between requests allows continuation of the conversation.
    """
    
    if dialogflow is None:
        print("Warning: google-cloud-dialogflow not installed.")
        return None
        
    if not project_id or project_id == 'your-project-id':
        print("Warning: DIALOGFLOW_PROJECT_ID not configured.")
        return None

    try:
        session_client = dialogflow.SessionsClient()
        session = session_client.session_path(project_id, session_id)
        # print('Session path: {}\n'.format(session))

        text_input = dialogflow.TextInput(text=text, language_code=language_code)
        query_input = dialogflow.QueryInput(text=text_input)

        response = session_client.detect_intent(
            request={"session": session, "query_input": query_input}
        )

        return response.query_result.fulfillment_text
    except Exception as e:
        print(f"Dialogflow API Error: {e}")
        return None
