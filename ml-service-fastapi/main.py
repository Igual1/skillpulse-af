from fastapi import FastAPI
from pydantic import BaseModel
from pathlib import Path
import uuid

# [RF04] Lógica/suporte para orientação e acompanhamento sob autorização do usuário
# [RF05] Exposição ou atualização do progresso/status das execuções de treinamento de modelos
app = FastAPI(title="SkillPulse ML & RAG Service", version="1.0.0")

class ClassificacaoRequest(BaseModel):
    anosExperiencia: int = 1
    pontuacaoAvaliacao: int = 60

class RagRequest(BaseModel):
    colaboradorId: str = "COL-1"
    objetivo: str = "Capacitacao"

class TreinoRequest(BaseModel):
    modelo: str = "modelo-v1"

@app.get("/health")
def health():
    return {"status": "UP", "service": "ml-service-fastapi"}

@app.post("/classificar")
def classificar(req: ClassificacaoRequest):
    if req.pontuacaoAvaliacao >= 80 and req.anosExperiencia >= 3:
        nivel = "Senior"
    elif req.pontuacaoAvaliacao >= 50:
        nivel = "Pleno"
    else:
        nivel = "Junior"
    return {
        "nivelSugerido": nivel,
        "score": req.pontuacaoAvaliacao,
        "anosExperiencia": req.anosExperiencia,
        "latenciaEstimadaMs": 15,
        "motor": "fastapi-ml"
    }

@app.post("/rag/recomendar")
def recomendar(req: RagRequest):
    doc_path = Path("/app/docs/institucional.md")
    if not doc_path.exists():
        doc_path = Path("../docs/institucional.md")
    contexto = doc_path.read_text(encoding="utf-8") if doc_path.exists() else "Diretrizes institucionais padrao."
    return {
        "colaboradorId": req.colaboradorId,
        "objetivo": req.objetivo,
        "trechoInstitucionalRecuperado": contexto,
        "motor": "fastapi-rag"
    }

@app.post("/treinamentos")
def treinar(req: TreinoRequest):
    job_id = "ML-JOB-" + str(uuid.uuid4())[:8].upper()
    return {
        "jobId": job_id,
        "modelo": req.modelo,
        "status": "ACEITO_FASTAPI"
    }
