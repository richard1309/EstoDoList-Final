
# Importa a classe date para trabalhar com datas e validar os prazos das tarefas
from datetime import date

# Importa os recursos necessários do Flask para desenvolver a aplicação web
from flask import Flask, render_template, request, session, redirect, flash

# Importa funções do arquivo database.py responsáveis pela comunicação com o banco de dados
# consultar_tarefa() consulta as tarefas cadastradas
# inserir_tarefa() insere uma nova tarefa no banco de dados
from database import (consultar_tarefas, inserir_tarefa, buscar_tarefa, concluir_tarefa,reabrir_tarefa, alterar_tarefa, apagar_tarefa)


# Tupla que armazena as categorias disponíveis para classificar as tarefas
CATEGORIAS = ("Escola", "Trabalho", "Projetos", "Pessoal")

# Cria a aplicação Flask
app = Flask(__name__)

# Define a chave secreta utilizada pelo Flask para proteger sessões e mensagens flash
app.secret_key = "richard"


# Dados de acesso do administrador
# São utilizados para verificar as credenciais durante o login
ADMIN_EMAIL = "richEma@gmail.com"
ADMIN_SENHA = "123456"


# --------------------------------------------------
# FUNÇÃO DE VALIDAÇÃO DAS TAREFAS
# --------------------------------------------------

# Recebe os dados da tarefa e verifica se estão de acordo com as regras do sistema
def validar_tarefa(nome, descricao, categoria, prazo, prioridade, prazo_atual=None):

    # Cria uma lista vazia para armazenar possíveis mensagens de erro
    erros = []

    # Verifica se o nome possui menos de 5 ou mais de 30 caracteres
    # Também impede que o nome seja composto somente por números
    if len(nome) < 5 or len(nome) > 30 or nome.isdigit():
        erros.append("Nome: de 5 a 30 caracteres, não só números")

    # Verifica se a descrição ultrapassa o limite de 100 caracteres
    if len(descricao) > 100:
        erros.append("Descrição: no máximo 100 caracteres.")

    # Verifica se a categoria possui entre 5 e 30 caracteres
    # Também impede que seja composta somente por números
    if len(categoria) < 5 or len(categoria) > 30 or categoria.isdigit():
        erros.append("Categoria: de 5 a 30 caracteres, não só números")

    # Verifica se a prioridade corresponde a uma das opções permitidas
    # Somente ALTA, MEDIA ou BAIXA são aceitas
    if prioridade not in ("ALTA", "MEDIA", "BAIXA"):
        erros.append("Prioridade inválida")

    # --------------------------------------------------
    # VALIDAÇÃO DA DATA
    # --------------------------------------------------

    try:
        # Converte o texto recebido para uma data no formato ISO (AAAA-MM-DD)
        data = date.fromisoformat(prazo)

        # Compara a data informada com a data atual
        # Se o prazo for anterior ao dia de hoje, adiciona um erro
        if data < date.today() and prazo != prazo_atual:
            erros.append("Prazo: a data não pode ser no passado.")

    # Captura o erro caso a data informada não seja válida
    except ValueError:
        erros.append("Prazo: informe uma data válida.")

    # Retorna a lista contendo todos os erros encontrados
    # Se estiver vazia, significa que os dados passaram pelas validações
    return erros


# --------------------------------------------------
# ROTA PRINCIPAL - HOMEPAGE
# --------------------------------------------------

# Define a rota "/" como endereço da página inicial do sistema
@app.route("/")
def home():

    # Verifica se existe uma sessão de login ativa
    # Caso não exista, impede o acesso à página inicial
    if "login" not in session:
        return redirect("/login")

    # Consulta no banco de dados todas as tarefas cadastradas
    tarefas = consultar_tarefas()

    # Renderiza o arquivo index.html
    # Envia a lista de tarefas para que seja exibida na página
    return render_template("index.html", tarefas=tarefas)


# --------------------------------------------------
# ROTA DE LOGIN
# --------------------------------------------------

# Define a rota "/login" e permite receber requisições GET e POST
@app.route("/login", methods=["GET", "POST"])
def login():

    # Verifica se o usuário já está autenticado
    # Se estiver, redireciona diretamente para a página inicial
    if "login" in session:
        return redirect("/")

    # Verifica se a requisição é GET
    # Nesse caso, apenas apresenta a página de login
    if request.method == "GET":
        return render_template("login.html")

    # --------------------------------------------------
    # RECEBIMENTO DOS DADOS DO LOGIN (POST)
    # --------------------------------------------------

    # Obtém o e-mail preenchido no formulário HTML
    # O atributo name do campo HTML deve ser "email"
    email = request.form.get("email")

    # Obtém a senha preenchida no formulário HTML
    # O atributo name do campo HTML deve ser "senha"
    senha = request.form.get("senha")

    # Compara o e-mail e a senha informados com as credenciais do administrador
    if email == ADMIN_EMAIL and senha == ADMIN_SENHA:

        # Cria uma variável chamada "login" dentro da sessão
        # Isso indica que o usuário está autenticado
        session["login"] = True

        # Redireciona o usuário para a página inicial
        return redirect("/")

    else:
        # Se as credenciais estiverem incorretas,
        # apresenta novamente a página de login com uma mensagem de erro
        return render_template(
            "login.html",
            msgerro="E-mail ou senha estão incorretos!"
        )


# --------------------------------------------------
# ROTA DE LOGOUT - ENCERRAR SESSÃO
# --------------------------------------------------

# Define a rota "/logout", responsável por encerrar o acesso do usuário



# --------------------------------------------------
# TRATAMENTO DE ERRO - PÁGINA NÃO ENCONTRADA (404)
# --------------------------------------------------

# Identifica quando o usuário tenta acessar uma rota inexistente
@app.errorhandler(404)
def not_found(erro):

    # Exibe uma página personalizada de erro 404
    return render_template("erro404.html")


# --------------------------------------------------
# ROTA ADICIONAR TAREFA
# --------------------------------------------------

# Define a rota "/adicionar"
# GET: apresenta o formulário de cadastro
# POST: recebe e processa os dados preenchidos pelo usuário
@app.route("/adicionar", methods=["GET", "POST"])
def adicionar():

    # Verifica se o usuário está apenas acessando a página (GET)
    if request.method == "GET":

        # Apresenta o formulário de cadastro
        # Envia as categorias disponíveis
        # Envia um dicionário vazio porque ainda não existem dados preenchidos
        # Envia uma lista vazia porque ainda não existem erros
        return render_template(
            "formulario.html",
            categorias=CATEGORIAS,
            dados={},
            erros=[]
        )

    # --------------------------------------------------
    # RECEBIMENTO DOS DADOS DO FORMULÁRIO (POST)
    # --------------------------------------------------

    # Obtém o nome da tarefa enviado pelo formulário
    # O strip() remove espaços em branco do início e do final do texto
    # Se o campo não for enviado, utiliza uma string vazia
    nome_tarefa = request.form.get("nome_tarefa", "").strip()

    # Obtém a descrição da tarefa e remove espaços desnecessários nas extremidades
    descricao = request.form.get("descricao", "").strip()

    # Obtém a categoria selecionada pelo usuário
    categoria = request.form.get("categoria", "").strip()

    # Obtém a data limite da tarefa
    # Não utiliza strip() porque o campo date normalmente envia a data no formato ISO
    data_prazo = request.form.get("data_prazo", "")

    # Obtém o nível de prioridade selecionado no formulário
    prioridade = request.form.get("prioridade", "")

    # --------------------------------------------------
    # VALIDAÇÃO DOS CAMPOS
    # --------------------------------------------------

    # Chama a função validar_tarefa() e envia os cinco dados recebidos
    # O resultado da validação é armazenado na variável erros
    erros = validar_tarefa(
        nome_tarefa,
        descricao,
        categoria,
        data_prazo,
        prioridade
    )

    # Verifica se a lista erros possui algum elemento
    # Uma lista com elementos é considerada verdadeira (True)
    if erros:

        # Se houver erros, retorna o usuário ao formulário
        # Envia novamente as categorias disponíveis
        # Preserva os dados que já foram preenchidos pelo usuário
        # Envia a lista de erros para exibição no HTML
        return render_template(
            "formulario.html",
            categorias=CATEGORIAS,
            dados=request.form,
            erros=erros
        )

    # --------------------------------------------------
    # SALVAMENTO DA TAREFA NO BANCO DE DADOS
    # --------------------------------------------------

    # Chama a função inserir_tarefa() do arquivo database.py
    # Envia os dados da tarefa para serem armazenados no banco
    # Verifica se a função retornou True ou False
    if inserir_tarefa(
        nome_tarefa,
        descricao,
        categoria,
        data_prazo,
        prioridade
    ):

        # Se o cadastro for realizado com sucesso,
        # cria uma mensagem temporária de confirmação
        flash("Tarefa adicionada com sucesso!")

    else:

        # Se ocorrer algum problema durante a inserção,
        # apresenta uma mensagem informando que não foi possível salvar
        flash("Não foi possível salvar. Confira a conexão com o banco.")

    # Após tentar salvar, redireciona o usuário para a página inicial
    # A página inicial consulta novamente as tarefas cadastradas
    return redirect("/")

@app.route("/concluir/<int:idtarefa>", methods=["POST"])
def concluir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None or tarefa["status"] == "Concluída":
        flash("Não há o que concluir nessa tarefa.")
    elif concluir_tarefa(idtarefa):
        flash("Tarefa concluída. Bom trabalho!")
    else:
        flash("Não foi possível concluir a tarefa.")
    return redirect("/")

@app.route("/excluir/<int:idtarefa>", methods=["GET", "POST"])
def excluir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None:
        flash("Tabela não encontrada.")
        return redirect("/")
    if request.method == "GET":
        return render_template("confirmar_exclusao.html", tarefa=tarefa)
    apagar_tarefa(idtarefa)
    flash("Tarefa excluída.")
    return redirect("/")

@app.route("/editar/<int:idtarefa>", methods=["GET", "POST"])
def editar(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None:
        flash("Tarefa não encontrada.")
        return redirect("/")
    if request.method == "GET":
        return render_template("formulario.html", categorias=CATEGORIAS, dados=tarefa, erros=[])

    # POST: nome vazio mantém o valor atual
    nome_tarefa = request.form.get("nome_tarefa", "").strip()
    nome_tarefa = nome_tarefa or tarefa["nome_tarefa"]

    descricao = request.form.get("descricao", "").strip()
    categoria = request.form.get("categoria", "").strip()
    prazo_atual = tarefa["data_prazo"].isoformat()
    data_prazo = request.form.get("data_prazo", "") or prazo_atual
    prioridade = request.form.get("prioridade", "")

# Passo 6: validar os campos aqui
    erros = validar_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade, prazo_atual)
    if erros:
        return render_template("formulario.html", categorias=CATEGORIAS, dados= request.form, erros=erros)

# Passo 7: gravar no banco aqui
    if alterar_tarefa(idtarefa, nome_tarefa, descricao, categoria, data_prazo, prioridade):
        flash("Tarefa atualizada.")
    else:
        flash("Não foi possível atualizar a tarefa.")
    return redirect("/")




@app.route("/reabrir/<int:idtarefa>", methods=["POST"])
def reabrir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)

    if tarefa is None or tarefa["status"] != "Concluída":
        flash("Não há o que reabrir nessa tarefa.")
    elif reabrir_tarefa(idtarefa):
        flash("Tarefa reaberta com sucesso!")
    else:
        flash("Não foi possível reabrir a tarefa.")
    return redirect("/")







@app.route("/logout")
def logout():
    session.clear()
    flash("Você saiu do sistema.")
    return redirect("/login")

@app.before_request
def proteger_rotas():
    publicas = ("login", "static")
    if request.endpoint not in publicas and not session.get("login"):
        return redirect("/login")

# Verifica se este arquivo está sendo executado diretamente
# Evita iniciar o servidor automaticamente caso seja importado por outro arquivo
if __name__ == "__main__":

    # Inicia o servidor Flask
    # debug=True ativa o modo de depuração durante o desenvolvimento
    # port=5000 define a porta utilizada para acessar a aplicação
    app.run(debug=True, port=5000)

    # host='0.0.0.0' permite que o servidor aceite conexões
    # de outros dispositivos na rede, se a rede e o firewall permitirem

