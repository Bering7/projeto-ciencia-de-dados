import pymysql
from fastapi import APIRouter, Depends, HTTPException, Response

from banco import ERRO_DUPLICADO, ERRO_FK_PAI_EM_USO, conectar
from modelos import NovoTutor
from seguranca import exigir_token

router = APIRouter(prefix="/tutores", tags=["Tutores"])


def buscar_tutor(cursor, tutor_id: int):
    cursor.execute(
        "SELECT id, nome, telefone, email FROM tutores WHERE id = %s",
        (tutor_id,),
    )
    tutor = cursor.fetchone()
    if tutor is None:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return tutor


@router.get("")
def listar_tutores():
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT id, nome, telefone, email FROM tutores ORDER BY id")
            tutores = cursor.fetchall()
    return {"total": len(tutores), "tutores": tutores}


@router.get("/{tutor_id}")
def obter_tutor(tutor_id: int):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            return buscar_tutor(cursor, tutor_id)


@router.get("/{tutor_id}/pets")
def listar_pets_do_tutor(tutor_id: int):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            tutor = buscar_tutor(cursor, tutor_id)
            cursor.execute(
                "SELECT id, nome, especie, raca, data_nascimento, peso_kg "
                "FROM pets WHERE tutor_id = %s ORDER BY id",
                (tutor_id,),
            )
            pets = cursor.fetchall()
    return {"tutor": tutor, "total": len(pets), "pets": pets}


@router.post("", status_code=201)
def cadastrar_tutor(tutor: NovoTutor, token: str = Depends(exigir_token)):
    sql = "INSERT INTO tutores (nome, telefone, email) VALUES (%s, %s, %s)"
    valores = (tutor.nome, tutor.telefone, tutor.email)
    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        if erro.args[0] == ERRO_DUPLICADO:
            raise HTTPException(status_code=409, detail="Já existe um tutor com esse e-mail")
        raise
    return {"id": novo_id, "mensagem": "Tutor cadastrado com sucesso"}


@router.put("/{tutor_id}")
def alterar_tutor(tutor_id: int, tutor: NovoTutor, token: str = Depends(exigir_token)):
    sql = "UPDATE tutores SET nome = %s, telefone = %s, email = %s WHERE id = %s"
    valores = (tutor.nome, tutor.telefone, tutor.email, tutor_id)
    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                buscar_tutor(cursor, tutor_id)  # 404 se não existir
                cursor.execute(sql, valores)
                conexao.commit()
                return buscar_tutor(cursor, tutor_id)
    except pymysql.err.IntegrityError as erro:
        if erro.args[0] == ERRO_DUPLICADO:
            raise HTTPException(status_code=409, detail="Já existe um tutor com esse e-mail")
        raise


@router.delete("/{tutor_id}", status_code=204)
def excluir_tutor(tutor_id: int, token: str = Depends(exigir_token)):
    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute("DELETE FROM tutores WHERE id = %s", (tutor_id,))
                excluidos = cursor.rowcount
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        # Regra escolhida: tutor com pets cadastrados não pode ser excluído
        if erro.args[0] == ERRO_FK_PAI_EM_USO:
            raise HTTPException(
                status_code=409,
                detail="Tutor possui pets cadastrados e não pode ser excluído",
            )
        raise
    if excluidos == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return Response(status_code=204)
