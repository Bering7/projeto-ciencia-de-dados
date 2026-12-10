from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from banco import conectar

bearer = HTTPBearer(auto_error=False)


def exigir_token(credenciais: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credenciais is None:
        raise HTTPException(status_code=401, detail="Token não informado")

    token = credenciais.credentials
    sql = "SELECT id FROM tokens WHERE token = %s AND expira_em > NOW()"
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (token,))
            encontrado = cursor.fetchone()

    if encontrado is None:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")
    return token
