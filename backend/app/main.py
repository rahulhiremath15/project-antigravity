import os
import json
import shutil
import sys
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from dotenv import load_dotenv

# --- 1. ROBUST PATH CONFIGURATION ---
# Get the absolute path of the folder containing this script (backend/app)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# Get the parent folder (backend)
BACKEND_ROOT = os.path.dirname(CURRENT_DIR)

# --- 2. FIND & LOAD .ENV ---
# Try looking in 'backend/app/.env'
env_path = os.path.join(CURRENT_DIR, '.env')
if not os.path.exists(env_path):
    # Try looking in 'backend/.env'
    env_path = os.path.join(BACKEND_ROOT, '.env')

print(f"[*] Loading environment from: {env_path}")
load_dotenv(dotenv_path=env_path)

# Verify Key
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    print("\n❌ CRITICAL ERROR: API Key missing.")
    print("Please create a file named '.env' in the 'backend' folder with this content:")
    print('GEMINI_API_KEY="AIzaSy..."\n')

# --- 3. FIX DATA PATHS ---
# Ensure we always use 'backend/data' regardless of where we run python from
DATA_DIR = os.path.join(BACKEND_ROOT, "data")
LEGACY_DIR = os.path.join(DATA_DIR, "legacy_codebase")
MODERN_DIR = os.path.join(DATA_DIR, "modernized_code")
REPORT_FILE = os.path.join(DATA_DIR, "verification_report.json")
GRAPH_FILE = os.path.join(DATA_DIR, "logic_graph.json")

# Create directories if they don't exist
if not os.path.exists(DATA_DIR): os.makedirs(DATA_DIR)
if not os.path.exists(LEGACY_DIR): os.makedirs(LEGACY_DIR)
if not os.path.exists(MODERN_DIR): os.makedirs(MODERN_DIR)

# --- 4. IMPORT AGENTS ---
# Try standard import, fallback to relative for different run contexts
try:
    import archaeologist
    import transmuter
    import verifier
except ImportError:
    # If running as a package, we might need this, 
    # but for simple 'python main.py' execution, the above usually works 
    # if files are in the same directory.
    # Adding current dir to sys.path helps find siblings.
    sys.path.append(CURRENT_DIR)
    import archaeologist
    import transmuter
    import verifier

app = FastAPI(title="Antigravity API", version="1.0")

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- GLOBAL STATE ---
system_logs = [{"sender": "ai", "text": "System Online. Waiting for artifacts..."}]

def add_log(sender, text):
    system_logs.append({"sender": sender, "text": text})

# --- ENDPOINTS ---

@app.get("/")
def read_root():
    return {"status": "Antigravity System Online"}

@app.get("/status")
def get_system_status():
    # 1. Check for Logic Graph
    graph_data = None
    if os.path.exists(GRAPH_FILE):
        try:
            with open(GRAPH_FILE, "r") as f:
                graph_data = json.load(f)
        except:
            pass

    # 2. Check for Verification Report
    verify_data = None
    if os.path.exists(REPORT_FILE):
        try:
            with open(REPORT_FILE, "r") as f:
                verify_data = json.load(f)
        except:
            pass

    return {
        "logs": system_logs,
        "graph": graph_data,
        "verification": verify_data
    }

@app.post("/api/ingest")
async def ingest_files(files: List[UploadFile] = File(...)):
    # SAFE CLEANUP: Don't delete the folder, just empty it if possible
    if not os.path.exists(LEGACY_DIR):
        os.makedirs(LEGACY_DIR)
    else:
        # Try to delete files inside, ignore errors if locked
        for filename in os.listdir(LEGACY_DIR):
            file_path = os.path.join(LEGACY_DIR, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
            except Exception as e:
                print(f"[!] Warning: Could not delete {file_path}: {e}")

    saved_files = []
    for file in files:
        file_location = os.path.join(LEGACY_DIR, file.filename)
        # Use a context manager to ensure the file is closed immediately after writing
        try:
            with open(file_location, "wb+") as file_object:
                file_object.write(file.file.read())
            saved_files.append(file.filename)
        except Exception as e:
            print(f"[!] Error saving file {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to save {file.filename}")
    
    add_log("user", f"Uploaded {len(saved_files)} legacy artifacts.")
    
    # 3. Trigger Archaeology automatically
    try:
        # Pass the directory path string
        context, _ = archaeologist.ingest_files(LEGACY_DIR)
        
        if context:
            add_log("ai", "Ingesting legacy code into Gemini Context Window...")
            graph = archaeologist.analyze_legacy_code(context)
            if graph:
                archaeologist.save_logic_graph(graph, GRAPH_FILE)
                add_log("ai", f"Logic Graph generated. Identified {len(graph.get('nodes', []))} nodes.")
            else:
                add_log("ai", "Analysis failed: No graph returned from AI.")
        else:
             add_log("ai", "Ingestion failed: No context generated.")

    except Exception as e:
        add_log("ai", f"Error during analysis: {str(e)}")
        # Print full trace for debugging
        import traceback
        traceback.print_exc()

    return {"message": "Ingestion Complete"}

@app.post("/api/transmute")
def run_transmuter_endpoint():
    add_log("user", "Initiating Transmutation Protocol...")
    try:
        if not os.path.exists(GRAPH_FILE):
             raise HTTPException(status_code=400, detail="Logic Graph not found.")
             
        with open(GRAPH_FILE, 'r') as f:
            graph_context = f.read()
        
        # Ensure modern dir exists (using absolute path)
        if not os.path.exists(MODERN_DIR):
            os.makedirs(MODERN_DIR)

        files_generated = []
        for filename in os.listdir(LEGACY_DIR):
            if filename.endswith(".cbl"):
                filepath = os.path.join(LEGACY_DIR, filename)
                with open(filepath, 'r') as f:
                    content = f.read()
                
                add_log("ai", f"Transmuting {filename} to Go...")
                go_code = transmuter.transmute_code(filename, content, graph_context)
                
                if go_code:
                    new_name = filename.lower().replace(".cbl", ".go").replace("-", "_")
                    save_path = os.path.join(MODERN_DIR, new_name)
                    with open(save_path, 'w') as f:
                        f.write(go_code)
                    files_generated.append(new_name)
        
        add_log("ai", f"Transmutation Complete. {len(files_generated)} microservices deployed.")
        return {"status": "success", "files": files_generated}

    except Exception as e:
        add_log("ai", f"Transmutation Failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/verify")
def run_verifier_endpoint():
    add_log("user", "Running Twin-Core Verification...")
    try:
        # Pass the absolute report path
        verifier.run_verification(REPORT_FILE)
        
        if os.path.exists(REPORT_FILE):
            add_log("ai", "Verification Successful. Parity Certificate Generated.")
            return {"status": "verified"}
        else:
            add_log("ai", "Verification Failed. No report generated.")
            raise HTTPException(status_code=500, detail="Verification failed")
            
    except Exception as e:
        add_log("ai", f"Verification Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reset")
def reset_system():
    global system_logs
    system_logs = [{"sender": "ai", "text": "System Reset. Ready for new ingestion."}]
    
    files_to_delete = [GRAPH_FILE, REPORT_FILE]
    for f in files_to_delete:
        if os.path.exists(f):
            try:
                os.remove(f)
            except:
                pass
            
    return {"status": "System Reset Complete"}

if __name__ == "__main__":
    import uvicorn
    # Reload=True helps during development but might cause double-loading of env
    uvicorn.run(app, host="0.0.0.0", port=8000)