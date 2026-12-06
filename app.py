import os
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-this-key")

database_url = os.environ.get("DATABASE_URL", "sqlite:///ong_do_amor.db")

if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("FLASK_ENV") == "production"
db = SQLAlchemy(app)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.String(20), nullable=False, default="voluntario")
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha, method="scrypt")

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

class Animal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    especie = db.Column(db.String(20), nullable=False)
    sexo = db.Column(db.String(20), nullable=False)
    idade_meses = db.Column(db.Integer)
    porte = db.Column(db.String(20), nullable=False)
    descricao = db.Column(db.Text)
    foto_url = db.Column(db.String(500))
    status = db.Column(db.String(40), nullable=False, default="Disponível")
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)

class Adocao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    animal_id = db.Column(db.Integer, db.ForeignKey("animal.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    nome_interessado = db.Column(db.String(100), nullable=False)
    telefone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150))
    data_solicitacao = db.Column(db.Date, default=date.today)
    status = db.Column(db.String(30), default="Em análise", nullable=False)
    observacao = db.Column(db.Text)
    animal = db.relationship("Animal", backref="adocoes")

class Doacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)
    descricao = db.Column(db.String(200), nullable=False)
    valor = db.Column(db.Numeric(10, 2))
    quantidade = db.Column(db.Numeric(10, 2))
    unidade = db.Column(db.String(30))
    nome_doador = db.Column(db.String(100))
    data_recebimento = db.Column(db.Date, default=date.today)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Faça login para continuar.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def current_user():
    return db.session.get(Usuario, session.get("usuario_id"))

@app.route("/")
def index():
    if "usuario_id" in session:
        return redirect(url_for("painel"))
    return redirect(url_for("login"))

@app.route("/criar-primeiro-usuario", methods=["GET", "POST"])
def criar_primeiro_usuario():
    if Usuario.query.first():
        abort(404)
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        if not nome or not email or len(senha) < 8:
            flash("Preencha os campos. A senha deve ter pelo menos 8 caracteres.", "danger")
        else:
            user = Usuario(nome=nome, email=email, perfil="diretor")
            user.definir_senha(senha)
            db.session.add(user)
            db.session.commit()
            flash("Conta de diretor criada. Entre com seu e-mail e senha.", "success")
            return redirect(url_for("login"))
    return render_template("primeiro_usuario.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        user = Usuario.query.filter_by(email=email, ativo=True).first()
        if user and user.verificar_senha(senha):
            session.clear()
            session["usuario_id"] = user.id
            session["perfil"] = user.perfil
            session["nome"] = user.nome
            return redirect(url_for("painel"))
        flash("E-mail ou senha inválidos.", "danger")
    return render_template("login.html", primeiro_usuario_existe=Usuario.query.first() is not None)

@app.route("/sair")
@login_required
def sair():
    session.clear()
    flash("Você saiu do sistema.", "info")
    return redirect(url_for("login"))

@app.route("/painel")
@login_required
def painel():
    return render_template("painel.html",
        total_animais=Animal.query.count(),
        disponiveis=Animal.query.filter_by(status="Disponível").count(),
        adocoes=Adocao.query.count(),
        doacoes=Doacao.query.count())

@app.route("/animais")
@login_required
def animais():
    termo = request.args.get("q", "").strip()
    consulta = Animal.query
    if termo:
        consulta = consulta.filter(Animal.nome.ilike(f"%{termo}%"))
    return render_template("animais.html", animais=consulta.order_by(Animal.nome).all(), termo=termo)

@app.route("/animais/novo", methods=["GET", "POST"])
@login_required
def novo_animal():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        especie = request.form.get("especie")
        sexo = request.form.get("sexo")
        porte = request.form.get("porte")
        status = request.form.get("status")
        idade = request.form.get("idade_meses", "").strip()
        permitidos = {
            "especie": ["Cão", "Gato"],
            "sexo": ["Macho", "Fêmea", "Não informado"],
            "porte": ["Pequeno", "Médio", "Grande"],
            "status": ["Disponível", "Em processo de adoção", "Adotado"]
        }
        if (len(nome) < 2 or len(nome) > 80 or especie not in permitidos["especie"]
            or sexo not in permitidos["sexo"] or porte not in permitidos["porte"]
            or status not in permitidos["status"]):
            flash("Confira os campos obrigatórios e tente novamente.", "danger")
        elif idade and (not idade.isdigit() or int(idade) > 600):
            flash("A idade deve ser um número válido de meses.", "danger")
        else:
            animal = Animal(nome=nome, especie=especie, sexo=sexo, porte=porte,
                status=status, idade_meses=int(idade) if idade else None,
                descricao=request.form.get("descricao", "").strip(),
                foto_url=request.form.get("foto_url", "").strip() or None,
                usuario_id=session["usuario_id"])
            db.session.add(animal)
            db.session.commit()
            flash("Cadastro realizado com sucesso! O animal foi adicionado à lista.", "success")
            return redirect(url_for("animais"))
    return render_template("animal_form.html", animal=None)

@app.route("/animais/<int:animal_id>/editar", methods=["GET", "POST"])
@login_required
def editar_animal(animal_id):
    animal = db.get_or_404(Animal, animal_id)
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        especie = request.form.get("especie")
        sexo = request.form.get("sexo")
        porte = request.form.get("porte")
        status = request.form.get("status")
        if (len(nome) < 2 or len(nome) > 80
                or especie not in ["Cão", "Gato"]
                or sexo not in ["Macho", "Fêmea", "Não informado"]
                or porte not in ["Pequeno", "Médio", "Grande"]
                or status not in ["Disponível", "Em processo de adoção", "Adotado"]):
            flash("Confira os campos obrigatórios.", "danger")
        else:
            idade = request.form.get("idade_meses", "").strip()
            if idade and (not idade.isdigit() or int(idade) > 600):
                flash("Idade inválida.", "danger")
                return render_template("animal_form.html", animal=animal)
            animal.nome, animal.especie, animal.sexo, animal.porte, animal.status = nome, especie, sexo, porte, status
            animal.idade_meses = int(idade) if idade else None
            animal.descricao = request.form.get("descricao", "").strip()
            animal.foto_url = request.form.get("foto_url", "").strip() or None
            db.session.commit()
            flash("Animal atualizado.", "success")
            return redirect(url_for("animais"))
    return render_template("animal_form.html", animal=animal)

@app.route("/adocoes", methods=["GET", "POST"])
@login_required
def adocoes():
    if request.method == "POST":
        animal_id = request.form.get("animal_id", type=int)
        animal = db.session.get(Animal, animal_id) if animal_id else None
        nome = request.form.get("nome_interessado", "").strip()
        telefone = request.form.get("telefone", "").strip()
        if not animal or animal.status != "Disponível" or not nome or not telefone:
            flash("Selecione um animal disponível e preencha nome e telefone.", "danger")
        else:
            item = Adocao(animal_id=animal.id, usuario_id=session["usuario_id"],
                nome_interessado=nome, telefone=telefone,
                email=request.form.get("email", "").strip() or None)
            animal.status = "Em processo de adoção"
            db.session.add(item)
            db.session.commit()
            flash("Interesse de adoção registrado.", "success")
            return redirect(url_for("adocoes"))
    return render_template("adocoes.html",
        adocoes=Adocao.query.order_by(Adocao.data_solicitacao.desc()).all(),
        animais=Animal.query.filter_by(status="Disponível").order_by(Animal.nome).all())

@app.route("/adocoes/<int:adocao_id>/status", methods=["POST"])
@login_required
def atualizar_adocao(adocao_id):
    item = db.get_or_404(Adocao, adocao_id)
    novo = request.form.get("status")
    if novo not in ["Em análise", "Aprovado", "Recusado", "Concluído"]:
        abort(400)
    if novo == "Concluído":
        ja_adotado = Adocao.query.filter(Adocao.animal_id == item.animal_id, Adocao.status == "Concluído", Adocao.id != item.id).first()
        if ja_adotado:
            flash("Este animal já possui uma adoção concluída.", "danger")
            return redirect(url_for("adocoes"))
        item.animal.status = "Adotado"
    elif item.status == "Concluído":
        item.animal.status = "Disponível"
    elif novo == "Recusado":
        item.animal.status = "Disponível"
    item.status = novo
    db.session.commit()
    flash("Etapa da adoção atualizada.", "success")
    return redirect(url_for("adocoes"))

@app.route("/doacoes", methods=["GET", "POST"])
@login_required
def doacoes():
    if request.method == "POST":
        tipo = request.form.get("tipo")
        descricao = request.form.get("descricao", "").strip()
        doador = request.form.get("nome_doador", "").strip()
        if tipo not in ["Financeira", "Material"] or not descricao:
            flash("Informe o tipo e a descrição da doação.", "danger")
        else:
            valor = request.form.get("valor", "").replace(",", ".").strip()
            quantidade = request.form.get("quantidade", "").replace(",", ".").strip()
            try:
                item = Doacao(tipo=tipo, descricao=descricao, nome_doador=doador or None,
                    valor=float(valor) if tipo == "Financeira" and valor else None,
                    quantidade=float(quantidade) if tipo == "Material" and quantidade else None,
                    unidade=request.form.get("unidade", "").strip() or None,
                    usuario_id=session["usuario_id"])
                if tipo == "Financeira" and (item.valor is None or item.valor <= 0):
                    raise ValueError()
                if tipo == "Material" and (item.quantidade is None or item.quantidade <= 0):
                    raise ValueError()
                db.session.add(item)
                db.session.commit()
                flash("Doação registrada.", "success")
                return redirect(url_for("doacoes"))
            except (ValueError, TypeError):
                db.session.rollback()
                flash("Informe um valor ou quantidade maior que zero.", "danger")
    return render_template("doacoes.html", doacoes=Doacao.query.order_by(Doacao.data_recebimento.desc()).all())

@app.errorhandler(404)
def nao_encontrado(error):
    return render_template("erro.html", codigo=404, mensagem="Página não encontrada."), 404

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
