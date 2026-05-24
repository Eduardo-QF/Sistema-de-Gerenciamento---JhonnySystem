"""
Rotas da API de Instrutores.
Prefix: /api/instrutores
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from modulos import instrutores

router = APIRouter(prefix="/api/instrutores", tags=["Instrutores"])


class InstrutorCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    especialidade: str = ""
    data_contratacao: str  # formato YYYY-MM-DD


@router.get("/")
def listar():
    """Lista todos os instrutores."""
    return instrutores.listar_instrutores()


@router.post("/", status_code=201)
def cadastrar(dados: InstrutorCreate):
    """Cadastra um novo instrutor."""
    try:
        return instrutores.cadastrar_instrutor(dados.dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{instrutor_id}")
def obter(instrutor_id: int):
    """Busca instrutor por ID."""
    inst = instrutores.obter_instrutor(instrutor_id)
    if not inst:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    return inst


@router.delete("/{instrutor_id}")
def remover(instrutor_id: int):
    """Remove um instrutor."""
    if not instrutores.remover_instrutor(instrutor_id):
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    return {"mensagem": "Instrutor removido com sucesso"}
