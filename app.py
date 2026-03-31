from fastapi import FastAPI, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os
import shutil
import uvicorn
from ocr_utils import classify_document

app = FastAPI()

# Make sure folders exist to prevent mount errors
os.makedirs("static", exist_ok=True)
os.makedirs("classified_documents", exist_ok=True)

# Mount static files for frontend and document storage
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/classified_documents", StaticFiles(directory="classified_documents"), name="classified_documents")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Save the uploaded file temporarily
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Process the file via ocr_utils
    try:
        result = classify_document(temp_path)
        
        # Optionally, remove temporary file if you do not want to keep it in temp
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/documents")
async def list_documents():
    """List categorized documents."""
    base_dir = "classified_documents"
    if not os.path.exists(base_dir):
        return {"categories": {}}
        
    categories = {}
    for folder_name in os.listdir(base_dir):
        folder_path = os.path.join(base_dir, folder_name)
        if os.path.isdir(folder_path):
            files = os.listdir(folder_path)
            # Filter files (optional: ensure they are images)
            categories[folder_name] = [f for f in files if f.endswith(('.png', '.jpg', '.jpeg', '.pdf'))]
            
    return {"categories": categories}

@app.delete("/documents/{category}/{filename}")
async def delete_document(category: str, filename: str):
    file_path = os.path.join("classified_documents", category, filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            return {"status": "success", "message": f"Deleted {filename}"}
        except Exception as e:
            return {"status": "error", "message": f"Could not delete: {str(e)}"}
    return {"status": "error", "message": "File not found"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
