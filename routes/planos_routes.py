"""
Rotas da API de Planos.
Prefix: /api/planos
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, condecimal
from modulos import planos

router = APIRouter(prefix="/api/planos", tags=["Planos"])


class PlanoCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    valor: condecimal(max_digits=10, decimal_places=2)  # decimal
    duracao_meses: int = Field(..., ge=1)


@router.get("/")
def listar():
    """Lista todos os planos."""
    return planos.listar_planos()


@router.post("/", status_code=201)
def cadastrar(dados: PlanoCreate):
    """Cadastra um novo plano."""
    try:
        d = dados.dict()
        d["valor"] = float(d["valor"])  # Pydantic retorna Decimal, convertemos
        return planos.cadastrar_plano(d)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{plano_id}")
def obter(plano_id: int):
    """Busca plano por ID."""
    plano = planos.obter_plano(plano_id)
    if not plano:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    return plano


@router.delete("/{plano_id}")
def remover(plano_id: int):
    """Remove um plano."""
    if not planos.remover_plano(plano_id):
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    return {"mensagem": "Plano removido com sucesso"}
