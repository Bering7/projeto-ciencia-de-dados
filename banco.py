import os

import pymysql
from dotenv import load_dotenv

load_dotenv()

# Códigos de erro do MySQL que a API traduz para status HTTP
ERRO_DUPLICADO = 1062        # UNIQUE violado (ex.: e-mail repetido)              -> 409
ERRO_FK_PAI_EM_USO = 1451    # registro pai ainda referenciado (tutor com pets)   -> 409
ERRO_FK_INEXISTENTE = 1452   # chave estrangeira aponta para registro inexistente -> 422


def conectar():
    # Os dados de conexão podem ser trocados por variáveis de ambiente,
    # sem precisar mexer no código.
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "ceub123456"),
        database=os.getenv("DB_NAME", "petcare"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
