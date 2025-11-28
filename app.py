from flask import Flask, render_template, session, redirect, url_for, flash, request, make_response
from database import init_db, db
from models import Quarto, Usuario, TipoQuarto, Reserva, Hospede, Fatura
from popular_banco import popular_banco 
import os
from datetime import date

app = Flask(__name__)
app.secret_key = 'chave_super_secreta_hotel' 

init_db(app)

def setup_inicial():
    with app.app_context():
        db.create_all()
        if not Usuario.query.first(): popular_banco()
setup_inicial()

# --- AUXILIARES ---
def get_tema(): return request.cookies.get('tema_hotel', 'bg-gray-100')

@app.route('/mudar_tema/<cor>')
def mudar_tema(cor):
    resp = make_response(redirect(request.referrer or url_for('index')))
    resp.set_cookie('tema_hotel', cor, max_age=60*60*24*30)
    return resp

# --- LOGIN/LOGOUT ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = Usuario.query.filter_by(email=request.form['email']).first()
        if usuario and usuario.senha == request.form['senha']:
            session['user_id'] = usuario.id
            session['user_name'] = usuario.nome_completo
            session['perfil'] = usuario.perfil.nome_perfil
            return redirect(url_for('index'))
        flash('Login inválido', 'error')
    return render_template('login.html', tema=get_tema())

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- VISÃO GERAL (DASHBOARD) ---
@app.route('/')
def index():
    return render_template('index.html', tema=get_tema())

# === 1. PERFIL ADMINISTRADOR (Gestão Total) ===
@app.route('/admin/financeiro')
def relatorio_financeiro():
    if session.get('perfil') != 'Administrador': return redirect(url_for('index'))
    
    # Exemplo simples: Soma de todas as reservas
    total_reservas = db.session.query(db.func.sum(Reserva.valor_total)).scalar() or 0
    usuarios = Usuario.query.all()
    return render_template('admin_painel.html', total=total_reservas, usuarios=usuarios, tema=get_tema())

# === 2. PERFIL RECEPCIONISTA (Reservas e Check-in) ===
@app.route('/recepcao/reservas', methods=['GET', 'POST'])
def gerenciar_reservas():
    if session.get('perfil') not in ['Recepcionista', 'Administrador']:
        flash('Acesso negado.', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        nova_reserva = Reserva(
            data_checkin=date.fromisoformat(request.form['checkin']),
            data_checkout=date.fromisoformat(request.form['checkout']),
            valor_total=float(request.form['valor']),
            id_hospede=request.form['id_hospede'], # Num cenário real, seria um select
            status_reserva='Confirmada'
        )
        db.session.add(nova_reserva)
        db.session.commit()
        flash('Reserva Criada!', 'success')

    reservas = Reserva.query.all()
    hospedes = Hospede.query.all()
    return render_template('reservas.html', reservas=reservas, hospedes=hospedes, tema=get_tema())

# === 3. PERFIL CAMAREIRA (Lista de Quartos) ===
@app.route('/quartos')
def listar_quartos():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    # Hóspede não vê lista operacional
    if session.get('perfil') == 'Hóspede': return redirect(url_for('painel_hospede'))

    quartos = Quarto.query.all()
    return render_template('quartos.html', quartos=quartos, tema=get_tema())

@app.route('/quartos/editar/<numero>', methods=['GET', 'POST'])
def editar_quarto(numero):
    # Lógica de Permissão do Controller
    perfil = session.get('perfil')
    
    # Hóspede rejeitado
    if perfil == 'Hóspede': return redirect(url_for('index'))

    quarto = Quarto.query.get_or_404(numero)

    if request.method == 'POST':
        # Camareira só altera status_limpeza
        if perfil == 'Camareira':
            quarto.status_limpeza = request.form['status']
            db.session.commit()
            flash('Status de limpeza atualizado.', 'success')
            return redirect(url_for('listar_quartos'))
        
        # Admin e Recepção podem alterar tudo
        elif perfil in ['Administrador', 'Recepcionista']:
            quarto.status_limpeza = request.form['status']
            # Se for Admin, pode mudar tipo (regra extra)
            if perfil == 'Administrador' and 'id_tipo' in request.form:
                 quarto.id_tipo = request.form['id_tipo']
            
            db.session.commit()
            flash('Dados do quarto atualizados.', 'success')
            return redirect(url_for('listar_quartos'))

    tipos = TipoQuarto.query.all()
    return render_template('form_quarto.html', quarto=quarto, tipos=tipos, tema=get_tema())

# CRIAR QUARTOS - APENAS ADMIN
@app.route('/quartos/novo', methods=['GET', 'POST'])
def criar_quarto():
    # REGRA: Apenas Administrador configura quartos
    if session.get('perfil') != 'Administrador':
        flash('Acesso Negado: Apenas Administradores podem cadastrar quartos.', 'error')
        return redirect(url_for('listar_quartos'))

    if request.method == 'POST':
        numero = request.form['numero']
        if Quarto.query.get(numero):
            flash('Este número já existe.', 'error')
        else:
            # Se for Admin, ele pode escolher o tipo no formulário
            id_tipo = request.form.get('id_tipo')
            
            # Proteção caso o form não envie (embora deva enviar)
            if not id_tipo:
                 # Pega o primeiro tipo disponível como fallback
                 tipo_padrao = TipoQuarto.query.first()
                 id_tipo = tipo_padrao.id_tipo if tipo_padrao else 1

            novo = Quarto(
                numero_quarto=numero,
                id_tipo=id_tipo,
                status_limpeza='Sujo'
            )
            db.session.add(novo)
            db.session.commit()
            flash('Quarto criado com sucesso.', 'success')
            return redirect(url_for('listar_quartos'))

    tipos = TipoQuarto.query.all()
    return render_template('form_quarto.html', quarto=None, tipos=tipos, tema=get_tema())

# DELETE (Excluir Quarto) - Apenas Admin
@app.route('/quartos/deletar/<numero>')
def deletar_quarto(numero):
    # REGRA: Apenas Administrador exclui
    if session.get('perfil') != 'Administrador':
        flash('Apenas Admin pode excluir registros.', 'error')
        return redirect(url_for('listar_quartos'))

    quarto = Quarto.query.get_or_404(numero)
    
    # Verifica se tem reservas ativas antes de excluir (Boa prática)
    # Como não temos relacionamento direto fácil aqui sem carregar, vamos tentar deletar direto
    # Se der erro de Foreign Key, o banco avisa, mas vamos simplificar:
    try:
        db.session.delete(quarto)
        db.session.commit()
        flash('Quarto removido.', 'success')
    except:
        db.session.rollback()
        flash('Erro ao excluir. O quarto pode ter reservas vinculadas.', 'error')
        
    return redirect(url_for('listar_quartos'))

# === 4. PERFIL HÓSPEDE (Painel Pessoal) ===
@app.route('/minha_area')
def painel_hospede():
    if session.get('perfil') != 'Hóspede': return redirect(url_for('index'))

    # Busca o registro de Hospede ligado ao Usuário logado
    hospede = Hospede.query.filter_by(id_usuario_sistema=session['user_id']).first()
    
    minhas_reservas = []
    if hospede:
        minhas_reservas = hospede.reservas
    
    return render_template('painel_hospede.html', reservas=minhas_reservas, tema=get_tema())

if __name__ == '__main__':
    if not os.path.exists('instance'): os.makedirs('instance')
    app.run(debug=True)