import firebase_admin
from firebase_admin import credentials, firestore
import ollama

# 1. Setup Firebase
cred = credentials.Certificate("hacktech-6761a-firebase-adminsdk-fbsvc-d7d9783fc3.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# 2. Define the Tool (The function the AI can call)
def get_repair_status(order_id):
    """Retrieves the status of a repair from Firestore using the Order ID."""
    doc_ref = db.collection('repairs').document(order_id)
    doc = doc_ref.get()
    if doc.exists:
        return str(doc.to_dict())
    return "Order ID not found."

# 3. The Conversation Loop (Simplified for the competition)
def ask_ai(user_input):
    # This is a system prompt to tell the AI its job
    system_prompt = (
        "You are the HakaTech Assistant. If a user asks for their repair status, "
        "use the get_repair_status tool. You must respond in a professional tone."
    )
    
    # We use the 'tools' parameter so Ollama knows what it can do
    response = ollama.chat(
        model='llama3.1:8b',
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_input}
        ],
        tools=[get_repair_status] # Passing the function directly
    )

    # Check if the AI wants to call a tool
    if response['message'].get('tool_calls'):
        for tool in response['message']['tool_calls']:
            if tool['function']['name'] == 'get_repair_status':
                # Execute the real Python function
                order_id = tool['function']['arguments']['order_id']
                result = get_repair_status(order_id)
                
                # Give the result back to the AI to "speak" to the user
                final_response = ollama.chat(
                    model='llama3.1:8b',
                    messages=[
                        {'role': 'user', 'content': user_input},
                        response['message'],
                        {'role': 'tool', 'content': result}
                    ]
                )
                return final_response['message']['content']
    
    return response['message']['content']

# Test it
print(ask_ai("What is the status of my repair HT-01846?"))