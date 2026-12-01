"""Configurações compartilhadas. A senha NUNCA fica no código (vai para o GitHub)."""
import os
from getpass import getpass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
CSV = RAIZ / "dados" / "csv"
SQL = RAIZ / "sql"
SAIDA = RAIZ / "saida" / "dbsia"  # resultados do banco dbsia (a análise antiga ficou em saida/)
TABELAS = SAIDA / "tabelas"
GRAFICOS = SAIDA / "graficos"

IJUI = "431020"  # código IBGE (6 dígitos)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_NAME = os.getenv("DB_NAME", "dbsia")  # banco no padrão do professor (python/04_criar_dbsia.py)
_senha = os.getenv("DB_PASSWORD")


def senha():
    global _senha
    if _senha is None:
        _senha = getpass(f"Senha do MySQL ({DB_USER}@{DB_HOST}): ")
    return _senha


def engine():
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL
    url = URL.create("mysql+pymysql", username=DB_USER, password=senha(), host=DB_HOST,
                     port=DB_PORT, database=DB_NAME, query={"charset": "utf8mb4"})
    return create_engine(url)
