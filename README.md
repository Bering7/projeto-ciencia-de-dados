# API PetCare — Trabalho 2 (FastAPI)

API REST da clínica veterinária PetCare, feita com FastAPI, PyMySQL e MySQL.
Qualquer pessoa pode consultar tutores e pets. Só funcionários autenticados por token podem cadastrar, alterar e excluir.

## Integrantes

- Renato Lopes
- Lucas Teixeira
- Henrique moura

## Como rodar

1. **Crie o banco.** No MySQL Workbench (ou no terminal), execute o `banco.sql` inteiro:

   ```bash
   mysql -u root -p < banco.sql
   ```

   O script apaga e recria o banco `petcare` com as tabelas e os dados de exemplo (6 tutores, 11 pets e 1 usuário).

2. **Crie o ambiente virtual e instale as dependências:**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   # source .venv/bin/activate   # Linux/macOS
   pip install -r requirements.txt
   ```

3. **Confira a conexão com o banco.** Por padrão a API conecta em `localhost:3306` com usuário `root` e senha `ceub123456`.
   Se o seu MySQL for diferente, defina as variáveis de ambiente `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` e `DB_NAME` antes de iniciar. Por exemplo, no PowerShell: `$env:DB_PASSWORD = "minha-senha"`.

4. **Inicie a API:**

   ```bash
   fastapi dev main.py
   ```

   A API sobe em http://127.0.0.1:8000 e a documentação automática fica em http://127.0.0.1:8000/docs.

5. **Teste as rotas.** Abra o `requisicoes.http` no VS Code com a extensão **REST Client** e execute as requisições de cima para baixo. O token do login e os ids criados são reaproveitados automaticamente.
   No `/docs`, faça `POST /login`, copie o token e cole no botão **Authorize**.

## Usuário de teste

| E-mail              | Senha        |
|---------------------|--------------|
| `admin@petcare.com` | `petcare123` |

A senha fica gravada só como hash bcrypt (`senha_hash`) e nunca aparece nas respostas.

## Rotas

| Método | Rota                       | Token | Sucesso                     | Erros                  |
|--------|----------------------------|-------|-----------------------------|------------------------|
| POST   | `/login`                   | não   | 200 com o token             | 401, 422               |
| POST   | `/logout`                  | sim   | 204                         | 401                    |
| GET    | `/tutores`                 | não   | 200 com total e lista       | —                      |
| GET    | `/tutores/{tutor_id}`      | não   | 200                         | 404                    |
| GET    | `/tutores/{tutor_id}/pets` | não   | 200 com os pets do tutor    | 404                    |
| POST   | `/tutores`                 | sim   | 201 com o id criado         | 401, 409, 422          |
| PUT    | `/tutores/{tutor_id}`      | sim   | 200 com o tutor alterado    | 401, 404, 409, 422     |
| DELETE | `/tutores/{tutor_id}`      | sim   | 204                         | 401, 404, 409          |
| GET    | `/pets`                    | não   | 200, filtro `?especie=`     | 422 espécie inválida   |
| GET    | `/pets/{pet_id}`           | não   | 200 com o nome do tutor     | 404                    |
| POST   | `/pets`                    | sim   | 201 com o id criado         | 401, 422               |
| PUT    | `/pets/{pet_id}`           | sim   | 200 com o pet alterado      | 401, 404, 422          |
| DELETE | `/pets/{pet_id}`           | sim   | 204                         | 401, 404               |

## Regra para excluir tutores

**Um tutor que ainda tem pets cadastrados não pode ser excluído.** A chave estrangeira `pets.tutor_id` usa `ON DELETE RESTRICT`. Quando o tutor tem pets, o MySQL devolve o erro 1451 e a API responde **409** com a mensagem "Tutor possui pets cadastrados e não pode ser excluído".
Para excluir o tutor, primeiro exclua (ou transfira para outro tutor, via `PUT /pets/{id}`) os pets dele. Assim nenhum histórico de pet é apagado sem querer. No banco de exemplo, o tutor 6 (Fábio Santos) não tem pets e pode ser excluído direto.

## Organização do código

| Arquivo            | Conteúdo                                                                       |
|--------------------|--------------------------------------------------------------------------------|
| `main.py`          | cria o `FastAPI` e registra as rotas                                           |
| `banco.py`         | função `conectar()` (PyMySQL) e os códigos de erro do MySQL (1062, 1451, 1452) |
| `modelos.py`       | modelos Pydantic `Login`, `NovoTutor` e `NovoPet`, com as validações            |
| `seguranca.py`     | dependência `exigir_token`, usada com `Depends` nas rotas protegidas           |
| `rotas_auth.py`    | `/login` e `/logout`                                                           |
| `rotas_tutores.py` | CRUD de tutores                                                                |
| `rotas_pets.py`    | CRUD de pets (com JOIN no tutor e filtro por espécie)                          |

Todo o SQL usa `%s` com os valores passados separados em `cursor.execute(sql, valores)`. Nenhum valor vindo do cliente é colado no SQL.

## Comparação: PHP × Python

Na versão PHP do Trabalho 1, quase tudo era feito à mão. Um roteador lia `$_SERVER['REQUEST_METHOD']` e a URL, separava os parâmetros com expressões regulares e chamava a função certa. Cada rota precisava ler o corpo com `json_decode(file_get_contents('php://input'))`, validar campo por campo com vários `if`, montar as mensagens de erro e chamar `http_response_code()` e `header('Content-Type: application/json')`. Também era preciso responder 404 e 405 para rotas inexistentes.
No FastAPI, os decoradores (`@router.get`, `@router.post`...) cuidam do roteamento e da conversão dos parâmetros de URL para `int`. Os modelos Pydantic substituem todo o bloco de validação: `Field(min_length=...)`, `EmailStr`, `Literal` e um `field_validator` para a data futura já devolvem 422 com a lista de erros. A conversão para JSON, os status padrão das rotas e a documentação interativa em `/docs` (com o botão Authorize para o token) vêm de graça. A verificação do token, que no PHP era uma função chamada no começo de cada rota protegida, aqui virou uma dependência injetada com `Depends(exigir_token)`.
O que continuou igual foi a parte do banco: o SQL escrito à mão, as consultas parametrizadas, o `commit()` e a tradução dos erros 1062/1451/1452 do MySQL. O hash bcrypt do PHP (`password_hash`) também é compatível com o `bcrypt.checkpw` do Python. No geral, a versão Python ficou bem menor e mais fácil de ler, e o esforço ficou concentrado nas regras de negócio, e não na infraestrutura HTTP.
