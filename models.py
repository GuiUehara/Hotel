from database import db
from datetime import datetime

# Tabela Perfis
class Perfil(db.Model):
    __tablename__ = 'perfis'
    id = db.Column(db.Integer, primary_key=True)
    nome_perfil = db.Column(db.String(50), nullable=False)
    
    # Relacionamento com Usuários
    usuarios = db.relationship('Usuario', backref='perfil', lazy=True)

# Tabela Usuários
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(50), nullable=False) 
    perfil_id = db.Column(db.Integer, db.ForeignKey('perfis.id'), nullable=False)

# Tabela Tipos de Quarto
class TipoQuarto(db.Model):
    __tablename__ = 'tipos_quarto'
    id_tipo = db.Column(db.Integer, primary_key=True)
    nome_tipo = db.Column(db.String(50), unique=True, nullable=False)
    capacidade_maxima = db.Column(db.Integer, nullable=False)
    preco_diaria_base = db.Column(db.Float, nullable=False) # Usando Float para SQLite
    descricao = db.Column(db.Text)

    quartos = db.relationship('Quarto', backref='tipo', lazy=True)

# Tabela Quartos
class Quarto(db.Model):
    __tablename__ = 'quartos'
    numero_quarto = db.Column(db.String(10), primary_key=True)
    status_limpeza = db.Column(db.String(20), nullable=False, default='Sujo')
    localizacao = db.Column(db.String(50))
    id_tipo = db.Column(db.Integer, db.ForeignKey('tipos_quarto.id_tipo'), nullable=False)

# Tabela Hospedes
class Hospede(db.Model):
    __tablename__ = 'hospedes'
    id_hospede = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150), nullable=False)
    documento = db.Column(db.String(50), unique=True, nullable=False)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100), unique=True)
    id_usuario_sistema = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)

    reservas = db.relationship('Reserva', backref='hospede', lazy=True)

# Tabela Reservas
class Reserva(db.Model):
    __tablename__ = 'reservas'
    id_reserva = db.Column(db.Integer, primary_key=True)
    data_checkin = db.Column(db.Date, nullable=False)
    data_checkout = db.Column(db.Date, nullable=False)
    status_reserva = db.Column(db.String(30), nullable=False, default='Pendente')
    valor_total = db.Column(db.Float, nullable=False)
    
    # Foreign Keys
    numero_quarto = db.Column(db.String(10), db.ForeignKey('quartos.numero_quarto'), nullable=True) # Pode ser nulo se for pré-reserva
    id_hospede = db.Column(db.Integer, db.ForeignKey('hospedes.id_hospede'), nullable=False)

# Tabela Servicos
class Servico(db.Model):
    __tablename__ = 'servicos'
    id_servico = db.Column(db.Integer, primary_key=True)
    nome_servico = db.Column(db.String(100), nullable=False)
    preco = db.Column(db.Float, nullable=False)

# Tabelas Faturas e Itens
class Fatura(db.Model):
    __tablename__ = 'faturas'
    id_fatura = db.Column(db.Integer, primary_key=True)
    data_emissao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    valor_servicos = db.Column(db.Float, nullable=False)
    valor_diarias = db.Column(db.Float, nullable=False)
    status_pagamento = db.Column(db.String(20), nullable=False)
    id_reserva = db.Column(db.Integer, db.ForeignKey('reservas.id_reserva'), nullable=False)

class ItemFatura(db.Model):
    __tablename__ = 'itens_fatura'
    id_item = db.Column(db.Integer, primary_key=True)
    quantidade = db.Column(db.Integer, nullable=False, default=1)
    preco_unitario_registro = db.Column(db.Float, nullable=False)
    data_consumo = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    id_fatura = db.Column(db.Integer, db.ForeignKey('faturas.id_fatura'), nullable=False)
    id_servico = db.Column(db.Integer, db.ForeignKey('servicos.id_servico'), nullable=False)