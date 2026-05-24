"""
Módulo de conexão com o banco de dados PostgreSQL e criação automática das tabelas.
Usa psycopg2 e python-dotenv.
"""

import os
import psycopg2
from psycopg2 import OperationalError
from dotenv import load_dotenv

load_dotenv()

db_config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "jhonnysystem")
}


def obter_conexao():
    """
    Retorna nova conexão com o PostgreSQL.
    """
    try:
        # Força o uso de UTF-8 para evitar erros com acentos
        conn = psycopg2.connect(**db_config, options='-c client_encoding=UTF8')
        return conn
    except OperationalError as e:
        # Exibe o erro sem caracteres problemáticos
        print(f"Erro ao conectar ao PostgreSQL: {e}")
        raise


def criar_tabelas():
    """
    Cria as tabelas do sistema, se ainda não existirem.
    """
    comandos_sql = [
        """
        CREATE TABLE IF NOT EXISTS planos (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            valor NUMERIC(10,2) NOT NULL,
            duracao_meses INT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS alunos (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(150) NOT NULL,
            rgm VARCHAR(20) UNIQUE NOT NULL,
            plano_id INT,
            status_pagamento VARCHAR(20) DEFAULT 'em_dia'
                CHECK (status_pagamento IN ('em_dia', 'pendente', 'inadimplente')),
            data_matricula DATE NOT NULL,
            FOREIGN KEY (plano_id) REFERENCES planos(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS instrutores (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(150) NOT NULL,
            especialidade VARCHAR(100),
            data_contratacao DATE NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS funcionarios (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(150) NOT NULL,
            cargo VARCHAR(100) NOT NULL,
            data_admissao DATE NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS turmas (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            horario VARCHAR(50) NOT NULL,
            instrutor_id INT,
            capacidade_maxima INT DEFAULT 20,
            FOREIGN KEY (instrutor_id) REFERENCES instrutores(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS aluno_turma (
            aluno_id INT,
            turma_id INT,
            PRIMARY KEY (aluno_id, turma_id),
            FOREIGN KEY (aluno_id) REFERENCES alunos(id),
            FOREIGN KEY (turma_id) REFERENCES turmas(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS mensalidades (
            id SERIAL PRIMARY KEY,
            aluno_id INT NOT NULL,
            valor NUMERIC(10,2) NOT NULL,
            data_vencimento DATE NOT NULL,
            status VARCHAR(20) DEFAULT 'pendente'
                CHECK (status IN ('pago', 'pendente', 'atrasado')),
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS log_acoes (
            id SERIAL PRIMARY KEY,
            tipo_acao VARCHAR(100) NOT NULL,
            dados_json TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    ]

    conn = None
    try:
        conn = obter_conexao()
        cursor = conn.cursor()
        for comando in comandos_sql:
            cursor.execute(comando)
        conn.commit()

        # Seed: insere os 3 planos padrão se a tabela de planos estiver vazia
        cursor.execute("SELECT COUNT(*) FROM planos")
        total = cursor.fetchone()[0]
        if total == 0:
            cursor.execute("""
                INSERT INTO planos (nome, valor, duracao_meses) VALUES
                    ('Básico',         79.90,  1),
                    ('Intermediário', 129.90,  1),
                    ('Avançado',      199.90,  1)
            """)
            conn.commit()
            print("Planos padrão (Básico, Intermediário, Avançado) inseridos.")

        print("Tabelas verificadas/criadas com sucesso no PostgreSQL.")
    except Exception as e:
        print(f"Erro ao criar tabelas: {e}")
    finally:
        if conn and not conn.closed:
            cursor.close()
            conn.close()


if __name__ == "__main__":
    criar_tabelas()