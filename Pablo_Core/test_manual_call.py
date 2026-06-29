import google.generativeai as genai
import pablo_server

# 1. Remove the monkeypatched tools to simulate native CachedContent model
model = pablo_server.model
model._tools = None 

# 2. Start a standard chat (NO automatic function calling)
chat = model.start_chat()

# 3. Ask it to use a tool!
response = chat.send_message("What is the efficiency report?")
print("Response parts:", response.parts)

