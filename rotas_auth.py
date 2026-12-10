import secrets

import bcrypt
from fastapi import APIRouter, Depends, HTTPException, Response

from banco import conectar
from modelos import Login
from seguranca import exigir_token

router = APIRouter(tags=["Autenticação"])

VALIDADE_TOKEN_HORAS = 2


@router.post("/login")
def login(dados: Login):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id, senha_hash FROM usuarios WHERE email = %s",
                (dados.email,),
            )
            usuario = cursor.fetchone()

            # Mesma mensagem para e-mail inexistente e para senha errada
            if usuario is None or not bcrypt.checkpw(
                dados.senha.encode(), usuario["senha_hash"].encode()
            ):
                raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")

            token = secrets.token_hex(32)  # 64 caracteres aleatórios
            cursor.execute(
                "INSERT INTO tokens (usuario_id, token, expira_em) "
                "VALUES (%s, %s, NOW() + INTERVAL %s HOUR)",
                (usuario["id"], token, VALIDADE_TOKEN_HORAS),
            )
            conexao.commit()

            cursor.execute("SELECT expira_em FROM tokens WHERE id = %s", (cursor.lastrowid,))
            expira_em = cursor.fetchone()["expira_em"]

    return {"token": token, "tipo": "Bearer", "expira_em": expira_em}


@router.post("/logout", status_code=204)
def logout(token: str = Depends(exigir_token)):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("DELETE FROM tokens WHERE token = %s", (token,))
        conexao.commit()
    return Response(status_code=204)
