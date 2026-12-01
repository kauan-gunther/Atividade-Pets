import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql

app = FastAPI(title="API de tutores e pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "email": tutor["email"],
        "telefone": tutor["telefone"],
    }


def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "raca": pet["raca"],
        "idade": pet["idade"],
        "tutor_id": pet["tutor_id"],
    }


@app.get("/tutores", name="listartutores")
def listar_tutores():
    sql = "SELECT id, nome, email, telefone FROM tutores"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }


@app.get("/tutores/{tutor_id}", name="consultartutor")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT * FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    return {
        "dados": representar_tutor(tutores[0]),
        "didatica": {"sql": sql, "parametros": parametros},
    }


@app.get("/pets", name="listarpets")
def listar_pets():
    sql = "SELECT id, nome, especie, raca, idade, tutor_id FROM pets"
    pets = executar_sql(sql)

    return {
        "dados": [representar_pet(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }


@app.get("/pets/{pet_id}", name="consultarpet")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT * FROM pets WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    return {
        "dados": representar_pet(pets[0]),
        "didatica": {"sql": sql, "parametros": parametros},
    }