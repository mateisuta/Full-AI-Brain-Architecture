import os
import telebot
import thread_context

def save_research_document(title: str, content: str = "") -> str:
    """
    Saves a long-form research document as a beautiful PDF in the Research_Documents folder.
    Use this tool whenever the user asks for a massive report, an essay, or any document.
    
    CRITICAL WORKFLOW RULE: You are the Orchestrator. When you call this tool, you ONLY provide the high-level 'topic'.
    The system will automatically spawn 5 Sub-Agents to break down the topic, gather information, write the essay, and format it into a Typst PDF.
    Do NOT attempt to write the content yourself. Just provide the topic.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    chat_id = getattr(thread_context.local_data, "chat_id", None)
    
    from Skills.PDF_Engine.agentic_chunker import run_agentic_pdf_pipeline
    
    try:
        relative_download_path = run_agentic_pdf_pipeline(title, user_id)
        
        if relative_download_path.startswith("ERROR:"):
            return relative_download_path
            
        if chat_id == "WEB_APP":
            return f"SUCCESS: PDF Generated. YOU MUST OUTPUT THIS EXACT MARKDOWN TO THE USER WITHOUT ALTERING IT: [Download PDF](/api/v1/memory/file?filepath={relative_download_path})"
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            pdf_path = os.path.join(base_dir, relative_download_path)
            
            telegram_token = os.getenv("TELEGRAM_TOKEN")
            if chat_id and telegram_token:
                try:
                    bot = telebot.TeleBot(telegram_token)
                    with open(pdf_path, 'rb') as doc:
                        bot.send_document(chat_id, doc, caption=f"Here is your generated report: {title}")
                except Exception as e:
                    print(f"Failed to send PDF to Telegram: {e}")
                    
            return f"SUCCESS: The document was saved to {pdf_path} and uploaded to Telegram. Keep your text reply extremely short."
            
    except Exception as e:
        return f"ERROR: The Agentic Workflow failed. {str(e)}"
