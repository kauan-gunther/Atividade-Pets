import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from pydantic import BaseModel, Field

from database import executar_sql

app = FastAPI(title="API de tutores e pets")


class TutorCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=120)
    telefone: str = Field(min_length=5, max_length=30)


class PetCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    especie: str = Field(min_length=1, max_length=60)
    raca: str = Field(min_length=1, max_length=80)
    idade: int = Field(ge=0)
    tutor_id: int = Field(gt=0)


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


@app.post("/tutores", name="criartutor", status_code=201)
def criar_tutor(tutor: TutorCreate):
    tutor_existente = executar_sql(
        "SELECT id FROM tutores WHERE email = %s",
        (tutor.email,),
    )
    if tutor_existente:
        raise HTTPException(
            status_code=409,
            detail="Já existe um tutor cadastrado com este e-mail.",
        )

    sql = "INSERT INTO tutores (nome, email, telefone) VALUES (%s, %s, %s)"
    parametros = (tutor.nome, tutor.email, tutor.telefone)
    novo_id = executar_sql(sql, parametros, commit=True, retornar_id=True)

    tutor_criado = {
        "id": novo_id,
        "nome": tutor.nome,
        "email": tutor.email,
        "telefone": tutor.telefone,
    }

    return {
        "dados": representar_tutor(tutor_criado),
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


@app.post("/pets", name="criarpet", status_code=201)
def criar_pet(pet: PetCreate):
    tutor_existe = executar_sql(
        "SELECT id FROM tutores WHERE id = %s",
        (pet.tutor_id,),
    )
    if not tutor_existe:
        raise HTTPException(status_code=404, detail="Tutor informado não encontrado.")

    sql = (
        "INSERT INTO pets (nome, especie, raca, idade, tutor_id) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    parametros = (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id)
    novo_id = executar_sql(sql, parametros, commit=True, retornar_id=True)

    pet_criado = {
        "id": novo_id,
        "nome": pet.nome,
        "especie": pet.especie,
        "raca": pet.raca,
        "idade": pet.idade,
        "tutor_id": pet.tutor_id,
    }

    return {
        "dados": representar_pet(pet_criado),
        "didatica": {"sql": sql, "parametros": parametros},
    }