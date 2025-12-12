import os
import json
import time
import google.generativeai as genai
from colorama import Fore, Style, init
from google.api_core import exceptions

init()

API_KEY = os.getenv("GEMINI_API_KEY") 

if API_KEY:
    genai.configure(api_key=API_KEY)

# Use the model that you confirmed exists (even if it rate limits)
model = genai.GenerativeModel('gemini-2.5-flash')

def retry_request(func):
    """Decorator to retry function on 429 Resource Exhausted errors."""
    def wrapper(*args, **kwargs):
        retries = 3
        for i in range(retries):
            try:
                return func(*args, **kwargs)
            except exceptions.ResourceExhausted:
                wait_time = (i + 1) * 10
                print(f"{Fore.RED}[!] Quota exceeded. Retrying in {wait_time}s...{Style.RESET_ALL}")
                time.sleep(wait_time)
            except Exception as e:
                print(f"{Fore.RED}API Error: {e}{Style.RESET_ALL}")
                return None
        return None
    return wrapper

def ingest_files(directory):
    print(f"{Fore.BLUE}[*] Archaeologist Agent scanning: {directory}...{Style.RESET_ALL}")
    combined_context = ""
    file_list = []

    try:
        if not os.path.exists(directory):
             print(f"{Fore.RED}Directory '{directory}' not found.{Style.RESET_ALL}")
             return None, None

        for filename in os.listdir(directory):
            if filename.endswith(".cbl"):
                filepath = os.path.join(directory, filename)
                with open(filepath, 'r') as f:
                    content = f.read()
                    combined_context += f"\n<file name='{filename}'>\n{content}\n</file>\n"
                    file_list.append(filename)
    except Exception as e:
        print(f"{Fore.RED}Error reading files: {e}{Style.RESET_ALL}")
        return None, None

    return combined_context, file_list

@retry_request
def analyze_legacy_code(context):
    print(f"\n{Fore.YELLOW}[*] Uploading context to Gemini...{Style.RESET_ALL}")
    prompt = """
    You are an expert Mainframe Architect. Analyze this COBOL codebase.
    Extract the 'Logic Graph' of this system.
    Output strictly in JSON format (no markdown) with this structure:
    {
        "nodes": [{"id": "filename", "type": "program", "description": "..."}],
        "edges": [{"source": "filename", "target": "filename", "interaction": "CALL '...'"}],
        "business_rules": [{"file": "filename", "rule": "...", "severity": "HIGH/LOW"}]
    }
    Codebase:
    """ + context

    response = model.generate_content(prompt)
    text = response.text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)

def save_logic_graph(data, filepath):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"\n{Fore.GREEN}[SUCCESS] Logic Graph generated: {filepath}{Style.RESET_ALL}")