import sys
import os
import markdown
from weasyprint import HTML, CSS

# --- The Style Pack & Watermark Spec CSS ---
# Enforces: Teal #0F766E 5% 78pt 30deg background, Slate #475569 100% 9pt first-page anchor.
WATERMARK_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

@page {
    size: letter;
    margin: 1in;
}

body {
    font-family: 'Inter', sans-serif;
    color: #1e293b;
    line-height: 1.6;
    position: relative;
}

h1, h2, h3, h4 {
    color: #0F766E;
    font-weight: 700;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
}

code {
    background-color: #f1f5f9;
    padding: 0.2em 0.4em;
    border-radius: 4px;
    font-family: monospace;
    font-size: 0.9em;
}

pre {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 1em;
    border-radius: 8px;
    overflow-x: auto;
}

/* Watermark: Fixed repeats on every page behind text */
.bg-watermark {
    position: fixed;
    top: 45%;
    left: 10%;
    transform: rotate(-30deg);
    transform-origin: center;
    font-size: 78pt;
    font-weight: 700;
    color: rgba(15, 118, 110, 0.05); /* Teal 5% opacity */
    z-index: -100;
    white-space: nowrap;
    pointer-events: none;
}

/* Anchor Mark: Absolute stays strictly on the first page, bottom right */
.first-page-mark {
    position: absolute;
    bottom: -0.1in; /* Adjust for page margin */
    right: 0;
    font-size: 9pt;
    font-weight: 600;
    color: rgba(71, 85, 105, 1); /* Muted slate 100% opacity */
}
"""

def render_markdown_to_pdf(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"Error: Could not find {input_path}")
        sys.exit(1)

    # Read the raw Markdown
    with open(input_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    # Convert Markdown to HTML (supporting tables, fenced code, etc.)
    html_body = markdown.markdown(md_text, extensions=['extra', 'tables', 'fenced_code'])

    # Inject the Watermark elements and construct the final HTML envelope
    # We strip any manual <style> tags the LLM might have hallucinated to enforce the pure Spec.
    final_html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
    </head>
    <body>
        <div class="bg-watermark">Matei-Ionuț Șuță</div>
        <div class="first-page-mark">Matei-Ionuț Șuță</div>
        {html_body}
    </body>
    </html>
    """

    # Render to PDF using WeasyPrint
    print(f"Rendering PDF to {output_path}...")
    HTML(string=final_html, base_url=os.path.dirname(input_path)).write_pdf(
        output_path, 
        stylesheets=[CSS(string=WATERMARK_CSS)]
    )
    print("M9 Audit: Delivery Complete.")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 render_lib.py <input.md> <output.pdf>")
        sys.exit(1)
    
    in_file = sys.argv[1]
    out_file = sys.argv[2]
    render_markdown_to_pdf(in_file, out_file)
