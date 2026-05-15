from fastapi import FastAPI, File, UploadFile, Header, HTTPException, Request, Form, BackgroundTasks
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pandas as pd
import joblib
import shutil
import os
import uuid
import json
import traceback

from core.processor import TextProcessor
from core.trainer import ModelTrainer
from core.tester import ModelTester

app = FastAPI(title="Semantic API Core", version="3.0.0")

VALID_API_KEYS = ["987651234ALUITRYHGTYUJFREGTYU", "T7OKAVUZ9JL0PIDNOTGS1EW4UH4/FHVXMPCCWADHXW4"]
def verify_api_key(api_key: str):
    if api_key not in VALID_API_KEYS: raise HTTPException(status_code=401, detail="API Key inválida.")

os.makedirs("models", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
fake_db = {}

@app.get("/", response_class=HTMLResponse, tags=["Web Interface"])
async def read_root(request: Request):
    """Sirve la interfaz web principal (index.html)"""
    # VERSIÓN ACTUALIZADA PARA FASTAPI MODERNO
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/about", response_class=HTMLResponse, tags=["Web Interface"])
async def read_about(request: Request):
    """Sirve la página de Portfolio/Contacto (about.html)"""
    # VERSIÓN ACTUALIZADA PARA FASTAPI MODERNO
    return templates.TemplateResponse(request=request, name="about.html")

@app.post("/train")
async def train_model(file: UploadFile = File(...), lang: str = Form("en"), model_name: str = Form("Modelo"), model_description: str = Form(""), col_concepto: str = Form("Concept"), col_texto: str = Form("Description"), x_api_key: str = Header(...)):
    verify_api_key(x_api_key)
    temp_path = f"uploads/{file.filename}"
    with open(temp_path, "wb") as buffer: shutil.copyfileobj(file.file, buffer)
    try:
        df = pd.read_excel(temp_path, sheet_name=0)
        df.columns = df.columns.astype(str).str.strip()
        col_concepto = col_concepto.strip()
        col_texto = col_texto.strip()
        if col_concepto not in df.columns or col_texto not in df.columns:
            raise HTTPException(status_code=400, detail=f"Columnas inválidas. Encontradas: {df.columns.tolist()}")

        procesador = TextProcessor(lang=lang)
        entrenador = ModelTrainer(processor=procesador, window_size=5)
        entrenador.train(df_input=df, concept_col=col_concepto, text_col=col_texto)
        
        entrenador.model_data.update({"name": model_name, "description": model_description, "hierarchy_separator": "."})
        model_id = str(uuid.uuid4())
        entrenador.save_model(f"models/{model_id}.joblib")
        return JSONResponse(status_code=200, content={"message": "Éxito.", "model_id": model_id, "name": model_name})
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))
    finally: 
        if os.path.exists(temp_path): os.remove(temp_path)

@app.get("/export_model")
async def export_model(model_id: str, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)
    if not os.path.exists(f"models/{model_id}.joblib"): return JSONResponse(status_code=404, content={"message": "Modelo no encontrado"})
    try:
        model_data = joblib.load(f"models/{model_id}.joblib")
        matrix_dict = []
        for (term, tag), row in model_data["importance_matrix"].iterrows():
            clean_row = {k: v for k, v in row.to_dict().items() if v > 0.000001}
            if clean_row:
                clean_row.update({"term": term, "tag": tag})
                matrix_dict.append(clean_row)
        
        export_data = {
            "metadata": {"id": model_id, "name": model_data.get("name", ""), "language": model_data.get("trained_language", "en")},
            "concepts": model_data["concepts"],
            "reference_affinities": model_data.get("reference_affinities", {}),
            "importance_matrix": matrix_dict 
        }
        json_path = f"uploads/{model_id}_export.json"
        with open(json_path, "w", encoding="utf-8") as f: json.dump(export_data, f, ensure_ascii=False, indent=4)
        return FileResponse(path=json_path, filename=f"{model_data.get('name', 'modelo')}.json", media_type='application/json')
    except Exception as e: return JSONResponse(status_code=500, content={"message": str(e)})

@app.post("/import_model")
async def import_model(file: UploadFile = File(...), x_api_key: str = Header(None)):
    verify_api_key(x_api_key)
    try:
        data = json.loads(await file.read())
        df = pd.DataFrame(data["importance_matrix"]).set_index(["term", "tag"]).fillna(0.0)
        model_id = data["metadata"]["id"]
        joblib.dump({
            "name": data["metadata"]["name"], "trained_language": data["metadata"].get("language", "en"),
            "concepts": data["concepts"], "reference_affinities": data.get("reference_affinities", {}), "importance_matrix": df
        }, f"models/{model_id}.joblib")
        return JSONResponse(status_code=200, content={"model_id": model_id, "name": data["metadata"]["name"]})
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

def procesar_en_segundo_plano(request_id: str, pdf_path: str, model_id: str):
    fake_db[request_id]["request_state"] = 1
    try:
        metadata = joblib.load(f"models/{model_id}.joblib")
        tester = ModelTester(model_path=f"models/{model_id}.joblib", processor=TextProcessor(lang=metadata.get("trained_language", "en")))
        
        abs_affinities = tester.calculate_document_affinity(pdf_path)
        referencias = metadata.get("reference_affinities", {})
        
        total_score = sum(abs_affinities.values()) if sum(abs_affinities.values()) > 0 else 1
        legacy_records = []
        
        for concepto, valor_abs in abs_affinities.items():
            #if valor_abs <= 0: continue
            
            porcentaje_visual = (valor_abs / total_score) * 100
            ref_value = referencias.get(concepto, 0.0001)
            relativa = valor_abs / ref_value if ref_value > 0 else 0.0
            
            legacy_records.append({
                "id_target": str(concepto),
                "affinity_value": round(porcentaje_visual, 2), 
                "relative_affinity_value": round(relativa, 4), 
                "absolute_affinity": round(valor_abs, 6),      # Quitamos el _value
                "reference_affinity": round(ref_value, 6)      # En singular para coincidir con JS
            })
            
        fake_db[request_id]["results"] = legacy_records
        fake_db[request_id]["request_state"] = 2 
    except Exception as e:
        error_detallado = traceback.format_exc()
        print(f"EXPLOSIÓN EN EL MOTOR:\n{error_detallado}")
        fake_db[request_id]["request_state"] = -1 
        fake_db[request_id]["error"] = str(e)
    finally:
        if os.path.exists(pdf_path): os.remove(pdf_path)

@app.post("/upload_pdf")
async def legacy_upload_pdf(background_tasks: BackgroundTasks, file: UploadFile = File(...), model_id: str = Form(...), x_api_key: str = Header(None)):
    verify_api_key(x_api_key)
    if not os.path.exists(f"models/{model_id}.joblib"): raise HTTPException(status_code=404, detail="Modelo no existe.")
    request_id = str(uuid.uuid4())
    temp_pdf = f"uploads/{request_id}.pdf"
    with open(temp_pdf, "wb") as buffer: shutil.copyfileobj(file.file, buffer)
        
    fake_db[request_id] = {"request_state": 0, "results": []}
    background_tasks.add_task(procesar_en_segundo_plano, request_id, temp_pdf, model_id)
    return JSONResponse(status_code=200, content={"request_id": request_id})

@app.get("/get_document_affinities")
async def legacy_get_affinities(id_request: str, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)
    state = fake_db[id_request]["request_state"]
    if state == 0: return {"status": "waiting"}
    elif state == 1: return {"status": "processing"}
    elif state == 2: return {"status": "finished", "document_affinities": fake_db[id_request]["results"]}
    elif state == -1: 
        # CHIVATO: Enviamos el código 400 a Javascript con el error real
        err = fake_db[id_request].get("error", "Fallo Desconocido")
        return JSONResponse(status_code=400, content={"message": f"El motor matemático falló: {err}"})
    else: return JSONResponse(status_code=500, content={"message": "Error processing"})