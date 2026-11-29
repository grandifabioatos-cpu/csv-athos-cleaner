import io
import os
import pandas as pd
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Percorsi assoluti basati sulla posizione di questo file
BASE_DIR = Path(__file__).parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
TEMPLATES_DIR = FRONTEND_DIR / "templates"

app = FastAPI(title="CSV Cleaner Pro", version="1.0.0")

# Mount static files con percorso assoluto
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Templates con percorso assoluto
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/privacy")
async def privacy(request: Request):
    return templates.TemplateResponse("privacy.html", {"request": request})

@app.get("/terms")
async def terms(request: Request):
    return templates.TemplateResponse("terms.html", {"request": request})

@app.post("/clean")
async def clean_csv(file: UploadFile = File(...), rules: str = Form("default")):
    try:
        # Validazione base
        if not file.filename.endswith('.csv'):
            return {"error": "Solo file CSV sono accettati"}
        
        contents = await file.read()
        
        # Limite dimensione: 10MB
        if len(contents) > 10 * 1024 * 1024:
            return {"error": "File troppo grande. Massimo 10MB."}
        
        try:
            df = pd.read_csv(io.BytesIO(contents))
        except UnicodeDecodeError:
            df = pd.read_csv(io.BytesIO(contents), encoding='latin-1')

        if "remove_duplicates" in rules:
            df = df.drop_duplicates()
            
        if "strip_spaces" in rules:
            for col in df.select_dtypes(include=['object']).columns:
                df[col] = df[col].str.strip()
                
        if "fix_dates" in rules:
            for col in df.columns:
                if 'date' in col.lower() or 'data' in col.lower():
                    try:
                        df[col] = pd.to_datetime(df[col], errors='coerce')
                    except:
                        pass

        output_buffer = io.StringIO()
        df.to_csv(output_buffer, index=False)
        output_buffer.seek(0)

        return StreamingResponse(
            io.BytesIO(output_buffer.getvalue().encode('utf-8')),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=cleaned_{file.filename}"}
        )

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
