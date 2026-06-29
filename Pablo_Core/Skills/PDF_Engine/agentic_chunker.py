import os
import json
import time
from openai import OpenAI
import subprocess
import sys

try:
    import typst
except ImportError:
    print("[Agentic Chunker] Typst module missing. Installing automatically...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "typst"])
    import typst

from dotenv import load_dotenv
base_dir = os.path.dirname(os.path.abspath(__file__))
pablo_core_dir = os.path.dirname(os.path.dirname(base_dir))
load_dotenv(os.path.join(pablo_core_dir, '.env'))

deepseek_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

def read_lobe(lobe_name):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, "system_lobes", f"{lobe_name}.md")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def call_deepseek(prompt: str) -> str:
    response = deepseek_client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content or ""

def run_agentic_pdf_pipeline(topic: str, user_id: str):
    """Executes the 5-prompt Map-Reduce Agentic Workflow using DeepSeek."""
    
    # 1. Break down the topic into 3 prompts
    print("[Agentic Chunker] Phase 1: Breaking down topic into sub-prompts...")
    breakdown_prompt = f"""
    You are the Orchestrator Agent. The user wants a comprehensive PDF about: '{topic}'
    
    CRITICAL LANGUAGE INSTRUCTION: You MUST detect the language of the topic '{topic}'. 
    You MUST break this topic down into EXACTLY 3 distinct, highly detailed research prompts written EXACTLY in that same detected language.
    
    Return ONLY a valid JSON array of strings. Do NOT wrap it in markdown block quotes.
    Example: ["Gather information about...", "Explore the health benefits of...", "Analyze the chemical composition..."]
    """
    resp1_text = call_deepseek(breakdown_prompt)
    
    try:
        raw_json = resp1_text.strip()
        if raw_json.startswith("```json"):
            raw_json = raw_json[7:-3].strip()
        elif raw_json.startswith("```"):
            raw_json = raw_json[3:-3].strip()
        sub_prompts = json.loads(raw_json)
        if len(sub_prompts) != 3:
            # fallback
            sub_prompts = [f"Detailed history and origin of {topic}", f"Core mechanisms and science behind {topic}", f"Real-world applications and impact of {topic}"]
    except Exception as e:
        print("[Agentic Chunker] Failed to parse JSON. Using fallback prompts.")
        sub_prompts = [f"Detailed history and origin of {topic}", f"Core mechanisms and science behind {topic}", f"Real-world applications and impact of {topic}"]

    # 2. Parallel Extraction (Prompts 1, 2, 3)
    chunks = [""] * len(sub_prompts)
    print(f"[Agentic Chunker] Phase 2: Launching extraction for {len(sub_prompts)} sub-prompts in parallel...")
    
    import concurrent.futures
    def extract_chunk(i, p):
        extraction_prompt = f"""
        You are a highly analytical Research Agent.
        Your task: {p}
        
        CRITICAL LANGUAGE INSTRUCTION: You MUST write your entire response in the EXACT same language as the task prompt above. Do not use English unless the prompt is in English.
        
        Gather dense, profound, and factual information. Output a comprehensive markdown response.
        Do NOT write an intro or conclusion. Just pure, academic information.
        """
        chunk_text = call_deepseek(extraction_prompt)
        print(f"[Agentic Chunker] Extracted chunk {i+1} successfully.")
        return i, chunk_text

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(extract_chunk, i, p) for i, p in enumerate(sub_prompts)]
        for future in concurrent.futures.as_completed(futures):
            i, text = future.result()
            chunks[i] = text

    # 3. Step 1: Creation of Final Document (Prompt 4)
    print("[Agentic Chunker] Phase 3: Stitching chunks into massive essay...")
    all_chunks_text = "\n\n---\n\n".join([f"CHUNK {i+1}:\n{c}" for i, c in enumerate(chunks)])
    essay_prompt = f"""
    You are the PDF Editor Agent.
    Take the following 3 informational chunks and weave them into a massive, highly cohesive, single academic essay.
    
    CRITICAL LANGUAGE INSTRUCTION: You MUST write the final essay in the EXACT same language as the chunks provided below. Do not translate to English.
    
    CRITICAL STRUCTURE RULE: You MUST format the essay using the 'Idea Essay Prompt' standard:
    - Include a '**Thesis:**' and '**Counter-thesis:**' explicitly stated at the top.
    - Break the body into numbered sections with sharp claims (e.g., '1. The claim, sharply stated', '2. Mechanism', '3. Evidence').
    - Include an '**Operating rules:**' section summarizing actionable takeaways.
    - End with '**Open questions and limits of this report:**' and '**Sources:**'.
    
    Write in flowing paragraphs of mechanical causality. Ensure perfect flow and transitions. Use sophisticated, causal language.
    
    {all_chunks_text}
    """
    final_essay = call_deepseek(essay_prompt)
    
    # Save the markdown chunks and essay to Short_Term_Memory
    mem_dir = os.path.join(pablo_core_dir, "Short_Term_Memory", user_id)
    os.makedirs(mem_dir, exist_ok=True)
    
    with open(os.path.join(mem_dir, "draft_essay.md"), "w", encoding="utf-8") as f:
        f.write(final_essay)

    # 4. Step 2 & 3: Formatting & Stress Test (Prompt 5)
    print("[Agentic Chunker] Phase 4: Formatting to Typst...")
    typst_prompt = f"""
    You are the Typesetter Agent. Convert the following markdown essay into a perfect Typst document.
    You MUST wrap the entire document using this specific template call:
    
    #import "template.typ": project
    #show: project.with(
      title: "{topic.title()}",
      author: "Pablo Gustav API"
    )
    
    CRITICAL TYPST SYNTAX RULE: You MUST escape all `<` and `>` characters as `\\<` and `\\>` to prevent 'unclosed label' crashes. For example, write `p \\< 0.01` instead of `p < 0.01`.
    
    Convert all markdown headings (#) to Typst headings (=). 
    Convert all bold (**text**) to Typst bold (*text*).
    Return ONLY the raw Typst code. Do not wrap in ```typst tags.
    
    ESSAY:
    {final_essay}
    """
    typst_code = call_deepseek(typst_prompt).strip()
    if typst_code.startswith("```typst"):
        typst_code = typst_code[8:-3].strip()
    elif typst_code.startswith("```"):
        typst_code = typst_code[3:-3].strip()
        
    # Write to local file for compilation
    pdf_filename = f"Agentic_Report_{int(time.time())}.pdf"
    typ_path = os.path.join(mem_dir, "document.typ")
    pdf_path = os.path.join(mem_dir, pdf_filename)
    
    with open(typ_path, "w", encoding="utf-8") as f:
        f.write(typst_code)
        
    # Copy template to the memory directory so compilation finds it
    template_src = os.path.join(base_dir, "template.typ")
    template_dst = os.path.join(mem_dir, "template.typ")
    if os.path.exists(template_src):
        with open(template_src, "r") as src, open(template_dst, "w") as dst:
            dst.write(src.read())

    print("[Agentic Chunker] Phase 5: Compiling PDF via Typst with Auto-Correction Loop...")
    max_retries = 3
    for attempt in range(max_retries):
        try:
            typst.compile(typ_path, output=pdf_path)
            print(f"[Agentic Chunker] PDF successfully compiled at {pdf_path}")
            return f"Short_Term_Memory/{user_id}/{pdf_filename}"
        except Exception as e:
            error_msg = str(e)
            print(f"[Agentic Chunker] Typst compilation failed on attempt {attempt+1}: {error_msg}")
            if attempt == max_retries - 1:
                return f"ERROR: Typst Compilation failed permanently. Final error: {error_msg}"
                
            print("[Agentic Chunker] Triggering LLM Auto-Correction...")
            correction_prompt = f"""
            You are the Expert Typst Debugger Agent.
            The following Typst code failed to compile with this exact error:
            {error_msg}
            
            Find the syntax error and fix it. Return ONLY the fully corrected raw Typst code. Do not wrap in ```typst tags.
            
            CODE WITH ERROR:
            {typst_code}
            """
            typst_code = call_deepseek(correction_prompt).strip()
            if typst_code.startswith("```typst"):
                typst_code = typst_code[8:-3].strip()
            elif typst_code.startswith("```"):
                typst_code = typst_code[3:-3].strip()
                
            with open(typ_path, "w", encoding="utf-8") as f:
                f.write(typst_code)

    return f"ERROR: Typst Compilation failed permanently."

if __name__ == "__main__":
    res = run_agentic_pdf_pipeline("Why flowers smell good", "guest_user")
    print(res)
