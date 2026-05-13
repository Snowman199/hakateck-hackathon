import ollama

response = ollama.chat(model='llama3.1:8b', messages=[
  {
    'role': 'user',
    'content': 'Confirm you are ready to help with HakaTech repairs.',
  },
])
print(response['message']['content'])