import os
from google import genai
from google.genai import types

class ClientWrapper:
    def __init__(self):
        self._client = None
        
    def configure(self, api_key=None):
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._client = genai.Client(vertexai=True, api_key=api_key)
        
    def upload_file(self, path):
        if not self._client:
            self.configure()
        return self._client.files.upload(file=path)

_wrapper = ClientWrapper()

def configure(api_key=None):
    _wrapper.configure(api_key)

def upload_file(path):
    return _wrapper.upload_file(path)

class protos:
    class Part:
        def __init__(self, function_response=None):
            self.function_response = function_response
            
    class FunctionResponse:
        def __init__(self, name, response):
            self.name = name
            self.response = response

class caching:
    class CachedContent:
        @staticmethod
        def list():
            if not _wrapper._client:
                _wrapper.configure()
            try:
                caches = _wrapper._client.caches.list()
                return caches
            except Exception:
                return []
            
        @staticmethod
        def create(model, display_name, system_instruction, tools, ttl):
            if not _wrapper._client:
                _wrapper.configure()
            
            config = types.CreateCachedContentConfig(
                system_instruction=system_instruction,
                tools=tools,
                ttl=ttl
            )
            return _wrapper._client.caches.create(
                model="gemini-3.5-flash",
                display_name=display_name,
                config=config
            )

class GenerativeModel:
    def __init__(self, model_name, system_instruction=None, tools=None, safety_settings=None):
        if not _wrapper._client:
            _wrapper.configure()
        self.model_name = "gemini-3.5-flash"
        self.system_instruction = system_instruction
        self.tools = tools
        self._cached_content = None

    @classmethod
    def from_cached_content(cls, cached_content):
        model = cls(model_name="gemini-3.5-flash")
        model._cached_content = cached_content.name
        return model

    def start_chat(self, history=None, enable_automatic_function_calling=False):
        config_kwargs = {}
        if self.system_instruction:
            config_kwargs["system_instruction"] = self.system_instruction
        if self.tools:
            config_kwargs["tools"] = self.tools
        if self._cached_content:
            config_kwargs["cached_content"] = self._cached_content
            
        config_kwargs["safety_settings"] = [
            types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
        ]

        if enable_automatic_function_calling:
            config_kwargs["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=False)

        config = types.GenerateContentConfig(**config_kwargs)
        
        mapped_history = []
        if history:
            for item in history:
                if isinstance(item, dict):
                    parts = []
                    for p in item.get('parts', []):
                        if isinstance(p, str):
                            parts.append(types.Part.from_text(text=p))
                        else:
                            parts.append(p)
                    mapped_history.append(types.Content(role=item.get('role', 'user'), parts=parts))
                else:
                    mapped_history.append(item)

        chat = _wrapper._client.chats.create(model=self.model_name, config=config, history=mapped_history)
        return ChatAdapter(chat)

    def generate_content(self, contents, generation_config=None, safety_settings=None):
        config_kwargs = {}
        if self.system_instruction:
            config_kwargs["system_instruction"] = self.system_instruction
        if self.tools:
            config_kwargs["tools"] = self.tools
            
        config_kwargs["safety_settings"] = [
            types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
        ]
        
        if generation_config and isinstance(generation_config, dict) and "response_mime_type" in generation_config:
            config_kwargs["response_mime_type"] = generation_config["response_mime_type"]
            
        config = types.GenerateContentConfig(**config_kwargs)
        
        mapped_contents = []
        if not isinstance(contents, list):
            contents = [contents]
            
        for item in contents:
            if isinstance(item, dict) and "mime_type" in item and "data" in item:
                mapped_contents.append(types.Part.from_bytes(data=item["data"], mime_type=item["mime_type"]))
            else:
                mapped_contents.append(item)

        response = _wrapper._client.models.generate_content(
            model=self.model_name,
            contents=mapped_contents,
            config=config
        )
        return ResponseAdapter(response)

class ChatAdapter:
    def __init__(self, real_chat):
        self.real_chat = real_chat
        
    @property
    def history(self):
        return self.real_chat.get_history()
        
    def send_message(self, content, request_options=None):
        mapped_contents = []
        if not isinstance(content, list):
            content = [content]
            
        for item in content:
            if isinstance(item, protos.Part):
                fr = item.function_response
                mapped_contents.append(types.Part.from_function_response(name=fr.name, response=fr.response))
            elif isinstance(item, dict) and "mime_type" in item and "data" in item:
                mapped_contents.append(types.Part.from_bytes(data=item["data"], mime_type=item["mime_type"]))
            else:
                mapped_contents.append(item)
            
        response = self.real_chat.send_message(mapped_contents)
        return ResponseAdapter(response)

class ResponseAdapter:
    def __init__(self, real_response):
        self.real_response = real_response
        
    @property
    def text(self):
        try:
            return self.real_response.text
        except Exception:
            return ""
        
    @property
    def parts(self):
        extracted = []
        try:
            if self.real_response.candidates and self.real_response.candidates[0].content:
                for p in self.real_response.candidates[0].content.parts:
                    extracted.append(PartAdapter(p))
        except Exception:
            pass
        return extracted

class PartAdapter:
    def __init__(self, real_part):
        self.real_part = real_part
        if hasattr(real_part, 'function_call') and real_part.function_call:
            self.function_call = FunctionCallAdapter(real_part.function_call)
        else:
            self.function_call = None

class FunctionCallAdapter:
    def __init__(self, real_fc):
        self.name = real_fc.name
        self.args = real_fc.args

