"""
Rotas da API de Funcionários.
Prefix: /api/funcionarios
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from modulos import funcionarios

router = APIRouter(prefix="/api/funcionarios", tags=["Funcionários"])


class FuncionarioCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    cargo: str = Field(..., min_length=2, max_length=100)
    data_admissao: str  # formato YYYY-MM-DD


@router.get("/")
def listar():
    """Lista todos os funcionários."""
    return funcionarios.listar_funcionarios()


@router.post("/", status_code=201)
def cadastrar(dados: FuncionarioCreate):
    """Cadastra um novo funcionário."""
    try:
        return funcionarios.cadastrar_funcionario(dados.dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{funcionario_id}")
def obter(funcionario_id: int):
    """Busca funcionário por ID."""
    func = funcionarios.obter_funcionario(funcionario_id)
    if not func:
        raise HTTPException(status_code=404, detail="Funcionário não encontrado")
    return func


@router.delete("/{funcionario_id}")
def remover(funcionario_id: int):
    """Remove um funcionário."""
    if not funcionarios.remover_funcionario(funcionario_id):
        raise HTTPException(status_code=404, detail="Funcionário não encontrado")
    return {"mensagem": "Funcionário removido com sucesso"}
