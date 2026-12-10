import pymysql
from fastapi import APIRouter, Depends, HTTPException, Response

from banco import ERRO_FK_INEXISTENTE, conectar
from modelos import Especie, NovoPet
from seguranca import exigir_token

router = APIRouter(prefix="/pets", tags=["Pets"])

SQL_PET_COM_TUTOR = """
    SELECT p.id, p.nome, p.especie, p.raca, p.data_nascimento, p.peso_kg,
           p.tutor_id, t.nome AS tutor_nome
    FROM pets p
    JOIN tutores t ON t.id = p.tutor_id
"""


def buscar_pet(cursor, pet_id: int):
    cursor.execute(SQL_PET_COM_TUTOR + " WHERE p.id = %s", (pet_id,))
    pet = cursor.fetchone()
    if pet is None:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return pet


def traduzir_erro_pet(erro: pymysql.err.IntegrityError):
    if erro.args[0] == ERRO_FK_INEXISTENTE:
        return HTTPException(status_code=422, detail="O tutor informado não existe")
    return erro


@router.get("")
def listar_pets(especie: Especie | None = None):
    sql = SQL_PET_COM_TUTOR
    valores = ()
    if especie is not None:
        sql += " WHERE p.especie = %s"
        valores = (especie,)
    sql += " ORDER BY p.id"

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, valores)
            pets = cursor.fetchall()
    return {"total": len(pets), "pets": pets}


@router.get("/{pet_id}")
def obter_pet(pet_id: int):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            return buscar_pet(cursor, pet_id)


@router.post("", status_code=201)
def cadastrar_pet(pet: NovoPet, token: str = Depends(exigir_token)):
    sql = """
        INSERT INTO pets (nome, especie, raca, data_nascimento, peso_kg, tutor_id)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    valores = (pet.nome, pet.especie, pet.raca, pet.data_nascimento, pet.peso_kg, pet.tutor_id)
    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        raise traduzir_erro_pet(erro)
    return {"id": novo_id, "mensagem": "Pet cadastrado com sucesso"}


@router.put("/{pet_id}")
def alterar_pet(pet_id: int, pet: NovoPet, token: str = Depends(exigir_token)):
    sql = """
        UPDATE pets
        SET nome = %s, especie = %s, raca = %s, data_nascimento = %s, peso_kg = %s, tutor_id = %s
        WHERE id = %s
    """
    valores = (pet.nome, pet.especie, pet.raca, pet.data_nascimento, pet.peso_kg, pet.tutor_id, pet_id)
    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                buscar_pet(cursor, pet_id)  # 404 se não existir
                cursor.execute(sql, valores)
                conexao.commit()
                return buscar_pet(cursor, pet_id)
    except pymysql.err.IntegrityError as erro:
        raise traduzir_erro_pet(erro)


@router.delete("/{pet_id}", status_code=204)
def excluir_pet(pet_id: int, token: str = Depends(exigir_token)):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("DELETE FROM pets WHERE id = %s", (pet_id,))
            excluidos = cursor.rowcount
        conexao.commit()
    if excluidos == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return Response(status_code=204)
