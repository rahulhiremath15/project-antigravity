import os
import time
import google.generativeai as genai
from colorama import Fore, Style, init
from google.api_core import exceptions

init()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"

if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(MODEL_NAME)

def retry_request(func):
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

@retry_request
def transmute_code(filename, cobol_content, logic_graph):
    print(f"\n{Fore.CYAN}[*] Transmuting {filename} to Go...{Style.RESET_ALL}")
    
    prompt = f"""
    You are an expert Google Cloud Architect and Go Developer.
    CONTEXT: Logic Graph: {logic_graph}
    TASK: Rewrite this COBOL file into clean Golang.
    - Pure functions for calculations.
    - 'net/http' for main entry points.
    - Preserve hardcoded business rules.
    COBOL FILE ({filename}):
    {cobol_content}
    OUTPUT: Return ONLY the Go code. No markdown.
    """

    response = model.generate_content(prompt)
    code = response.text.replace("```go", "").replace("```", "").strip()
    return code