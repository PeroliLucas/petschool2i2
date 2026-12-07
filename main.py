import logging

from fastapi import FastAPI, HTTPException, Path, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql
from schemas import PetEntrada, TutorEntrada

app = FastAPI(title="API de tutores e pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


@app.get("/tutores")
def listar_tutores():
    sql = "SELECT id, nome, telefone FROM tutores ORDER BY id"
    tutores = executar_sql(sql, escrita=False)

    return {
        "dados": tutores,
        "didatica": {"sql": sql, "parametros": []},
    }


@app.get("/pets")
def listar_pets():
    sql = """
        SELECT id, nome, especie, raca, idade, tutor_id
        FROM pets
        ORDER BY id
    """.strip()
    pets = executar_sql(sql, escrita=False)

    return {
        "dados": pets,
        "didatica": {"sql": sql, "parametros": []},
    }


@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros, escrita=False)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": tutores[0],
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = """
        SELECT id, nome, especie, raca, idade, tutor_id
        FROM pets
        WHERE id = %s
    """.strip()
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros, escrita=False)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": pets[0],
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/tutores", status_code=201)
def criar_tutor(tutor: TutorEntrada, response: Response):
    sql = "INSERT INTO tutores (nome, telefone) VALUES (%s, %s)"
    parametros = (tutor.nome, tutor.telefone)
    resultado = executar_sql(sql, parametros, escrita=True)
    tutor_id = resultado["id_gerado"]

    response.headers["Location"] = f"/tutores/{tutor_id}"

    return {
        "dados": {
            "id": tutor_id,
            "nome": tutor.nome,
            "telefone": tutor.telefone,
        },
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/pets", status_code=201)
def criar_pet(pet: PetEntrada, response: Response):
    sql_tutor = "SELECT id FROM tutores WHERE id = %s"
    parametros_tutor = (pet.tutor_id,)
    tutores = executar_sql(sql_tutor, parametros_tutor, escrita=False)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """
        INSERT INTO pets (nome, especie, raca, idade, tutor_id)
        VALUES (%s, %s, %s, %s, %s)
    """.strip()
    parametros = (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id)
    resultado = executar_sql(sql, parametros, escrita=True)
    pet_id = resultado["id_gerado"]

    response.headers["Location"] = f"/pets/{pet_id}"

    return {
        "dados": {
            "id": pet_id,
            "nome": pet.nome,
            "especie": pet.especie,
            "raca": pet.raca,
            "idade": pet.idade,
            "tutor_id": pet.tutor_id,
        },
        "didatica": {
            "operacoes": [
                {"sql": sql_tutor, "parametros": list(parametros_tutor)},
                {"sql": sql, "parametros": list(parametros)},
            ]
        },
    }
