import google.generativeai as genai
import pablo_server

session = pablo_server.get_chat_session("test_user_foo")
print("Has tools:", hasattr(session.model, "_tools"))
response = session.send_message("What is the efficiency report?", request_options={"timeout": 600})
print("Response parts:", response.parts)
try:
    print("Response text:", response.text)
except Exception as e:
    print("Exception:", e)
