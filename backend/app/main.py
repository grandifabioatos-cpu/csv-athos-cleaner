import os
import io
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .services.cleaner import CSVProcessor

# Correzione percorsi: BASE_DIR punta alla cartella principale "csv-athos-cleaner"
BASE_DIR = Path(__file__).resolve().parent.parent.parent
STATIC_DIR = BASE_DIR / "frontend" / "static"
TEMPLATES_DIR = BASE_DIR / "frontend" / "templates"

app = FastAPI(title="CSV Athos Cleaner", version="2.0.0")

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html", {"request": request})

@app.get("/privacy")
async def privacy(request: Request):
    return templates.TemplateResponse(request, "privacy.html", {"request": request})

@app.get("/terms")
async def terms(request: Request):
    return templates.TemplateResponse(request, "terms.html", {"request": request})

@app.post("/api/clean")
async def clean(file: UploadFile = File(...), rules: str = Form("")):
    content = await file.read()

    error = CSVProcessor.validate_file(content, file.filename)
    if error:
        return JSONResponse(status_code=400, content={"error": error})

    rule_list = [r.strip() for r in rules.split(",") if r.strip()]
    result = CSVProcessor.process(content, rule_list)

    if not result["success"]:
        return JSONResponse(status_code=500, content={"error": result["error"]})

    response = StreamingResponse(
        io.BytesIO(result["data"].encode('utf-8')),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=ATHOS_cleaned_{file.filename}",
            "X-Athos-Stats": str(result["stats"]),
            "X-Athos-Preview": str(result["preview"])
        }
    )
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


