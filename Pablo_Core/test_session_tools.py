import google.generativeai as genai
import pablo_server

session = pablo_server.get_chat_session("test_user_foo")
print("Has tools:", hasattr(session.model, "_tools"))
if hasattr(session.model, "_tools"):
    print("Tools type:", type(session.model._tools))
    print("Tools:", session.model._tools)
