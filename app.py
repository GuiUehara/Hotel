from flask import Flask, render_template, session, redirect, url_for, flash, request, make_response
from database import init_db, db
from models import Quarto, Usuario
from popular_banco import popular_banco 

app = Flask(__name__)
app.secret_key = 'chave_super_secreta_hotel' 

# Inicializa banco
init_db(app)

# Popula banco se necessário
with app.app_context():
    popular_banco()

# --- FUNCIONALIDADE DE COOKIES (NOVO) ---
@app.route('/mudar_tema/<cor>')
def mudar_tema(cor):
    # As cores permitidas (para segurança)
    cores_validas = ['bg-gray-100', 'bg-blue-100', 'bg-green-100', 'bg-purple-100']
    
    if cor not in cores_validas:
        cor = 'bg-gray-100' # Padrão
    
    # Redireciona o usuário de volta para onde ele estava
    proxima_pagina = request.referrer or url_for('index')
    
    resposta = make_response(redirect(proxima_pagina))
    
    # Define o Cookie para durar 30 dias
    resposta.set_cookie('tema_hotel', cor, max_age=60*60*24*30)
    
    return resposta

# --- ROTAS PRINCIPAIS ---

@app.route('/')
def index():
    # Pega o tema do cookie (ou usa cinza padrão se não existir)
    tema_atual = request.cookies.get('tema_hotel', 'bg-gray-100')
    return render_template('index.html', tema=tema_atual)

@app.route('/login', methods=['GET', 'POST'])
def login():
    tema_atual = request.cookies.get('tema_hotel', 'bg-gray-100')
    
    if request.method == 'POST':
        email_form = request.form['email']
        senha_form = request.form['senha']

        usuario = Usuario.query.filter_by(email=email_form).first()

        # Validação simples (Texto puro conforme seu último pedido)
        if usuario and usuario.senha == senha_form:
            session['user_id'] = usuario.id
            session['user_name'] = usuario.nome_completo
            session['perfil'] = usuario.perfil.nome_perfil
            
            flash(f'Bem-vindo, {usuario.nome_completo}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email ou senha incorretos.', 'error')

    return render_template('login.html', tema=tema_atual)

@app.route('/quartos')
def listar_quartos():
    tema_atual = request.cookies.get('tema_hotel', 'bg-gray-100')
    
    # CONTROLE DE ACESSO (Requisito: Perfis de Acesso)
    if 'user_id' not in session:
        flash('Faça login para acessar.', 'error')
        return redirect(url_for('login'))
    
    # Regra: Hóspede não pode ver lista de limpeza (exemplo de restrição)
    if session.get('perfil') == 'Hóspede':
        flash('Acesso negado: Apenas funcionários podem ver a lista de quartos.', 'error')
        return redirect(url_for('index'))
        
    quartos = Quarto.query.all()
    return render_template('quartos.html', quartos=quartos, tema=tema_atual)

@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)