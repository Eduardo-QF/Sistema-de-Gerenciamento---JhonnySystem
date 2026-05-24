# 🏋️ JhonnySystem — Sistema de Gestão de Academia

Projeto de exercício de **Estruturas de Dados I** desenvolvido em Python com FastAPI, simulando um sistema completo de gestão de academia com listas encadeadas, filas, pilhas e algoritmos de ordenação.

---

## 📋 Sobre o Projeto

"JhonnySystem" é um sistema de gestão acadêmica que aplica os principais conceitos de estruturas de dados:

- Lista Encadeada para armazenamento de alunos em memória
- Fila (Queue) para controle de atendimento por ordem de chegada
- Pilha (Stack / LIFO) para histórico e desfazer ações
- Algoritmos de ordenação: **Bubble Sort** e **Merge Sort**
- Busca linear por nome e RGM
- Persistência em banco de dados **PostgreSQL**

---

## 🗂️ Estrutura de Pacotes

```
JhonnySystem/
├── main.py                        ← Inicialização do servidor FastAPI
├── database.py                    ← Conexão PostgreSQL e criação de tabelas
├── modulos/
│   ├── alunos.py                  ← Lista encadeada + CRUD de alunos
│   ├── planos.py                  ← Gestão de planos (Básico/Intermediário/Avançado)
│   ├── fila_servico.py            ← Fila de atendimento (Queue)
│   ├── historico.py               ← Pilha de ações (Stack LIFO)
│   ├── ordenacao.py               ← Bubble Sort e Merge Sort
│   └── metricas.py                ← Telemetria e métricas de desempenho
├── routes/
│   ├── alunos_routes.py           ← Rotas /api/alunos
│   ├── planos_routes.py           ← Rotas /api/planos
│   ├── fila_routes.py             ← Rotas /api/fila
│   ├── pilha_routes.py            ← Rotas /api/historico
│   └── dashboard_routes.py        ← Rotas /api/dashboard
└── static/
    ├── alunos.html                ← Tela de cadastro e busca
    ├── dashboard.html             ← Dashboard de métricas
    ├── fila.html                  ← Tela de controle de fila
    ├── historico.html             ← Tela de histórico
    └── js/
        └── main.js                ← Lógica do front-end
```

---

## 🎓 Módulos e Estruturas de Dados

### Alunos — Lista Encadeada
Classe base de armazenamento em memória com CRUD e busca.

| Atributo           | Tipo   | Descrição                                      |
|--------------------|--------|------------------------------------------------|
| `id`               | int    | Identificador único                            |
| `nome`             | str    | Nome completo do aluno                         |
| `rgm`              | str    | Registro Geral de Matrícula (máx. 8 caracteres)|
| `plano_id`         | int    | Referência ao plano contratado                 |
| `status_pagamento` | str    | `em_dia`, `pendente` ou `inadimplente`         |
| `data_matricula`   | date   | Data de matrícula (não pode ser futura)        |

---

### 📋 Planos
Planos fixos do sistema, disponíveis mesmo sem conexão com o banco.

| Plano         | Valor/mês  | Duração |
|---------------|------------|---------|
| Básico        | R$ 79,90   | 1 mês   |
| Intermediário | R$ 129,90  | 1 mês   |
| Avançado      | R$ 199,90  | 1 mês   |

---

### 🔃 Fila de Atendimento — Queue (FIFO)
Controla a ordem de atendimento dos alunos.

| Campo              | Descrição                                           |
|--------------------|-----------------------------------------------------|
| `horario_chamado`  | Timestamp de entrada na fila (identificador único)  |
| `id_aluno`         | Referência ao aluno                                 |
| `nome_aluno`       | Nome exibido na fila                                |
| `servico`          | Tipo de serviço solicitado                          |
| `horario_entrada`  | Horário de registro                                 |

**Operações:** `enqueue` (entrar na fila) · `dequeue` (chamar próximo) · `peek` (ver próximo) · `listar` (ver toda a fila)

---

### 📚 Histórico — Pilha (LIFO)
Registra e desfaz ações realizadas no sistema.

| Campo              | Descrição                                |
|--------------------|------------------------------------------|
| `tipo_acao`        | Tipo da ação registrada                  |
| `dados_anteriores` | Snapshot completo do dado antes da ação  |
| `timestamp`        | Momento em que a ação foi realizada      |

**Desfazer `exclusao_aluno`:** o aluno é **recadastrado automaticamente** no banco com todos os seus dados anteriores.

---

### ⚙️ Algoritmos de Ordenação

#### Bubble Sort
Compara e troca pares adjacentes iterativamente.

| Critério | Complexidade |
|----------|-------------|
| Melhor caso | O(n) |
| Pior caso   | O(n²) |

#### Merge Sort
Divide, ordena recursivamente e mescla sublistas.

| Critério | Complexidade |
|----------|-------------|
| Todos os casos | O(n log n) |

**Critérios de ordenação disponíveis:** `nome` · `rgm` · `debito`

---

## ⚙️ Mecânicas do Sistema

### Validações de Cadastro
```
RGM:            máximo 8 caracteres, sem espaços
Data Matrícula: não pode ser posterior à data atual
Status:         apenas 'em_dia', 'pendente' ou 'inadimplente'
```

### Busca
- Busca por **nome** ou **RGM** (substring, case-insensitive)
- Rota `/api/alunos/buscar?q=termo` retorna lista filtrada com tempo de execução em ms

### Controle de Fila
- Entrada registrada com `horario_chamado` como identificador único do chamado
- Atendimento segue ordem FIFO (primeiro a entrar, primeiro a ser atendido)
- Dashboard atualiza métricas a cada **5 segundos**

### Dashboard de Métricas
Exibe em tempo real:
- Tamanho atual e máximo histórico da fila
- Tempo médio de espera
- Total de alunos cadastrados
- Tempo de execução do último Bubble Sort e Merge Sort
- Profundidade atual da pilha de histórico
- **Distribuição de alunos por plano** com barra de percentual

---

## 🏟️ Rotas da API

### Alunos `/api/alunos`

| Método | Rota             | Descrição                        |
|--------|------------------|----------------------------------|
| GET    | `/`              | Lista todos os alunos            |
| POST   | `/`              | Cadastra novo aluno              |
| GET    | `/buscar?q=`     | Busca por nome ou RGM            |
| GET    | `/ordenar`       | Ordena com Bubble ou Merge Sort  |
| GET    | `/{id}`          | Busca aluno por ID               |
| DELETE | `/{id}`          | Remove aluno (registra no hist.) |

### Fila `/api/fila`

| Método | Rota         | Descrição                   |
|--------|--------------|-----------------------------|
| POST   | `/entrar`    | Entra na fila               |
| POST   | `/chamar`    | Chama o próximo da fila     |
| GET    | `/listar`    | Lista toda a fila           |
| GET    | `/proximo`   | Peek no próximo sem remover |

### Histórico `/api/historico`

| Método | Rota         | Descrição                          |
|--------|--------------|------------------------------------|
| POST   | `/desfazer`  | Desfaz última ação e restaura dado |
| GET    | `/topo`      | Ver ação no topo sem remover       |
| GET    | `/listar`    | Lista todas as ações registradas   |

---

## 🚀 Como Executar

### Pré-requisitos
- Python 3.10 ou superior
- PostgreSQL 13 ou superior instalado e rodando
- `pip` configurado

### Configuração do Banco

Crie um arquivo `.env` na raiz do projeto:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_NAME=jhonnysystem
```

Crie o banco no PostgreSQL:

```sql
CREATE DATABASE jhonnysystem;
```

As tabelas e os planos padrão são criados automaticamente ao iniciar o servidor.

### Instalação das Dependências

```bash
pip install -r requirements.txt
```

### Execução

```bash
uvicorn main:app --reload
```

Acesse no navegador: [http://localhost:8000](http://localhost:8000)

A documentação interativa da API estará em: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📺 Cenários Demonstrados no Sistema

O sistema executa os seguintes fluxos ao ser utilizado:

1. **Cadastro de Alunos** — nome, RGM (máx. 8 chars), plano, status e data de matrícula
2. **Busca e Ordenação** — filtro por nome/RGM e ordenação com Bubble Sort ou Merge Sort
3. **Controle de Fila** — entrada com timestamp, chamada FIFO e visualização da fila
4. **Histórico com Desfazer** — exclusão registrada na pilha e restauração automática no banco
5. **Dashboard em Tempo Real** — métricas de desempenho e distribuição de alunos por plano

---

## 🎓 Conceitos de Estruturas de Dados Aplicados

| Conceito           | Onde é aplicado                                                         |
|--------------------|-------------------------------------------------------------------------|
| Lista Encadeada    | `alunos.py` — armazenamento em memória, CRUD e busca linear             |
| Fila (FIFO)        | `fila_servico.py` — controle de atendimento por ordem de chegada        |
| Pilha (LIFO)       | `historico.py` — registro e desfazer de ações                           |
| Bubble Sort        | `ordenacao.py` — ordenação por comparação e troca de pares adjacentes   |
| Merge Sort         | `ordenacao.py` — ordenação por divisão e conquista recursiva            |
| Busca Linear       | `alunos.py` — varredura da lista por nome ou RGM                        |
| Hash / Timestamp   | `fila_servico.py` — identificador único do chamado por horário          |

---

## 📦 Dependências

```
fastapi
uvicorn
psycopg2-binary
python-dotenv
pydantic
```

Nenhuma dependência de front-end externa. O projeto usa HTML, CSS e JavaScript puros.

---

*Que seus dados sejam estruturados e seus algoritmos eficientes!* 🏋️📊⚡
#   S i s t e m a - d e - G e r e n c i a m e n t o - - - J h o n n y S y s t e m  
 