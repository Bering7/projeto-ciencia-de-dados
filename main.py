from fastapi import FastAPI

import rotas_auth
import rotas_pets
import rotas_tutores

app = FastAPI(
    title="API PetCare",
    description=(
        "API da clínica veterinária PetCare (Trabalho 2). "
        "Qualquer pessoa pode consultar tutores e pets; cadastrar, alterar e excluir "
        "exige login. Faça POST /login, copie o token e cole no botão **Authorize**."
    ),
    version="1.0.0",
)

app.include_router(rotas_auth.router)
app.include_router(rotas_tutores.router)
app.include_router(rotas_pets.router)


@app.get("/", tags=["Início"])
def inicio():
    return {"mensagem": "API PetCare no ar. Documentação em /docs"}
