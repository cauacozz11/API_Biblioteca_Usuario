from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Listas simulando banco de dados
livros = [
    {'id': 1, 'nome': 'Harry Potter', 'ano': 2004, 'disponivel': True},
    {'id': 2, 'nome': 'O Senhor dos Anéis', 'ano': 1954, 'disponivel': True},
    {'id': 3, 'nome': 'Percy Jackson', 'ano': 2005, 'disponivel': True},
    {'id': 4, 'nome': 'Dom Quixote', 'ano': 1605, 'disponivel': True},
    {'id': 5, 'nome': 'O Hobbit', 'ano': 1937, 'disponivel': True}
]

usuarios = [
    {'id': 1, 'nome': 'Cauã', 'idade': 19},
    {'id': 2, 'nome': 'Ana', 'idade': 22},
    {'id': 3, 'nome': 'João', 'idade': 30},
    {'id': 4, 'nome': 'Maria', 'idade': 25},
    {'id': 5, 'nome': 'Pedro', 'idade': 27}
]

# Define os campos necessários para cadastrar livros e usuários
class LivrosModelo(BaseModel):
    nome: str
    ano: int
    disponivel: bool
    
class UsuariosModelo(BaseModel):
    nome: str
    idade: int

def id_proximoLivro():
    """Retorna o próximo ID disponível para um livro"""
    maior = 0
    for liv in livros:
        if liv['id'] > maior:
            maior = liv['id']
    return maior + 1        

def id_proximoUsuario():
    """Retorna o próximo ID disponível para um usuário"""
    maior = 0
    for usu in usuarios:
        if usu['id'] > maior:
            maior = usu['id']
    return maior + 1          

@app.get('/livros')   # Lista todos os livros
def mostrar_todos_livros():
    return livros

@app.get('/livros/{id}')   # Retorna um livro específico pelo ID
def mostrar_livro_id(id: int):
    for l in livros:
        if l['id'] == id:
            return l
    return {'mensagem' : 'Livro não encontrado!'}

@app.delete('/livros/{id}')   # Remove um livro pelo ID
def deletar_livro(id: int):
    for l in livros:
        if l['id'] == id:
            livros.remove(l)
            return {'mensagem' : 'Livro deletado com sucesso!'}
    return {'mensagem' : 'Livro não encontrado!'}

@app.post('/livros')   # Cadastra um novo livro
def cadastrar_livro(NovoLivro: LivrosModelo):
    novo_livro = {'id': id_proximoLivro(), **NovoLivro.dict()}
    livros.append(novo_livro)
    return {'mensagem' : 'Livro cadastrado com sucesso!'}


@app.get('/usuarios')   # Lista todos os usuários
def mostrar_todos_usuarios():
    return usuarios

@app.get('/usuarios/{id}')   # Retorna um usuário específico pelo ID
def mostrar_usuario_id(id: int):
    for u in usuarios:
        if u['id'] == id:
            return u
    return {'mensagem' : 'Usuário não encontrado!'}

@app.delete('/usuarios{id}')   # Remove um usuário pelo ID
def deletar_usuario(id: int):
    for u in usuarios:
        if u['id'] == id:
            usuarios.remove(u)
            return {'mensagem' : 'Usuário deletado com sucesso!'}
    return {'mensagem' : 'Usuário não encontrado!'}    

@app.post('/usuarios')   # Cadastra um novo usuário
def cadastrar_usuario(NovoUsuario: UsuariosModelo):
    novo_usuario = {'id': id_proximoUsuario(), **NovoUsuario.dict()}
    usuarios.append(novo_usuario)
    return {'mensagem' : 'Usuário cadastrado com sucesso!'}  

@app.put('/usuarios/{id}')   # Atualiza os dados de um usuário existente
def atualizar_usuario(id: int, usuarioAtualizado: UsuariosModelo):
    for u in usuarios:
        if u['id'] == id:
            u.update(usuarioAtualizado.dict())
            return {'mensagem' : 'Usuário atualizado com sucesso!'}
    return {'mensagem' : 'Usuário não encontrado!'}     

@app.post('/alugar/{idUsu}/{idLivr}')   # Alugar um livro
def alugar_livro(idUsu: int, idLivr: int):
    """
    Usuário aluga um livro
    Regras:
    - Usuário precisa existir
    - Livro precisa existir
    - Livro precisa estar disponível
    """
    usuFinal = None
    livroFinal = None

    # procura usuário
    for usu in usuarios:
        if usu['id'] == idUsu:
                usuFinal = usu
                break          
    
    # procura livro
    for liv in livros:
        if liv['id'] == idLivr:
            if liv['disponivel'] == True:
                livroFinal = liv
                break
            else:
                return {'mensagem' : 'Esse livro não está disponível!'}

    if usuFinal == None:
        return {'mensagem' : 'Esse usuário não existe!'}
    if livroFinal == None:
        return {'mensagem' : 'Esse livro não existe!'}        

    # registra aluguel
    usuFinal['livro_alugado'] = livroFinal['nome']
    livroFinal['locador'] = usuFinal['nome']
    livroFinal['disponivel'] = False
    return {'mensagem' : 'Livro alugado com sucesso!'}

@app.put('/devolver/{idUsu}/{idliv}')   # Devolver um livro
def devolver_livro(idUsu: int, idliv: int):
    """
    Usuário devolve um livro
    Regras:
    - Usuário precisa existir
    - Usuário precisa ter alugado esse livro
    - Livro precisa existir
    """
    for usu in usuarios:
        if usu['id'] == idUsu:
            if 'livro_alugado' not in usu:
                return {'mensagem' : 'Esse usuário não alugou nenhum livro!'}

            for liv in livros:
                if liv['id'] == idliv:
                    if liv.get('locador') != usu['nome']:
                        return {'mensagem' : 'Esse livro não foi alugado por esse usuário!'}

                    # devolve livro
                    liv['disponivel'] = True
                    del liv['locador']
                    del usu['livro_alugado']
                    return {'mensagem' : 'Livro devolvido com sucesso!'}

            return {'mensagem' : 'Esse livro não existe!'}
    return {'mensagem' : 'Esse usuário não existe!'}  
