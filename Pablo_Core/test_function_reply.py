import google.generativeai as genai
import pablo_server

chat = pablo_server.model.start_chat()
response = chat.send_message("What is the efficiency report?")
print(response.parts)

func_name = response.parts[0].function_call.name
part = genai.protos.Part(function_response=genai.protos.FunctionResponse(name=func_name, response={"result": "Test successful"}))
response = chat.send_message(part)
print(response.text)

