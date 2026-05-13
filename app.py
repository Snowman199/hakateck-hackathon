import firebase_admin
from firebase_admin import credentials, firestore
import ollama

# --- 1. Firebase Initialization ---
# Ensure serviceAccountKey.json is in the same folder
cred = credentials.Certificate("hacktech-6761a-firebase-adminsdk-fbsvc-d7d9783fc3.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# --- 2. Tool Definitions (The AI's Hands) ---
def get_repair_status(order_id: str) -> str:
    """
    Retrieves the current status and device info for a HakaTech repair order.
    Args:
        order_id: The tracking code (e.g., 'HT-01846')
    """
    doc = db.collection('repairs').document(order_id).get()
    if doc.exists:
        data = doc.to_dict()
        return f"Device: {data.get('device')}, Status: {data.get('status')}, Client: {data.get('client')}"
    return "Error: Order ID not found in the database."

# Mapping for the execution logic
available_functions = {
    'get_repair_status': get_repair_status,
}

# --- 3. The Agent Logic ---
def run_hakatech_agent(user_prompt):
    model = 'llama3.1:8b'
    messages = [
        {'role': 'system', 'content': 'You are the HakaTech automated assistant. Use the provided tools to check repair statuses for customers.'},
        {'role': 'user', 'content': user_prompt}
    ]

    # First Pass: AI decides if it needs a tool
    response = ollama.chat(
        model=model,
        messages=messages,
        tools=[get_repair_status], # Llama 3.1 reads the docstring to understand this
    )

    # Second Pass: If tool calls are requested, execute them
    if response.message.tool_calls:
        messages.append(response.message) # Add AI's intent to history

        for tool in response.message.tool_calls:
            function_to_call = available_functions[tool.function.name]
            # Execute the real Python/Firebase function
            function_output = function_to_call(**tool.function.arguments)
            
            # Add the real-world result back to the AI
            messages.append({'role': 'tool', 'content': function_output})

        # Generate final natural language response
        final_response = ollama.chat(model=model, messages=messages)
        return final_response.message.content
    
    return response.message.content

# --- 4. Live Test ---
if __name__ == "__main__":
    print("--- HakaTech Local AI Agent Active ---")
    query = input("Customer: ")
    print("HakaTech AI:", run_hakatech_agent(query))