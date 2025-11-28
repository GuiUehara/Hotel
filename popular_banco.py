from database import db
from models import Perfil, TipoQuarto, Quarto, Servico, Hospede, Reserva, Usuario
from datetime import date

def popular_banco():
    # Verifica se já existem dados para não duplicar
    if Perfil.query.first():
        return

    # 1. Criar Perfis
    p_admin = Perfil(nome_perfil='Administrador')
    p_recep = Perfil(nome_perfil='Recepcionista')
    p_cama = Perfil(nome_perfil='Camareira')
    p_hosp = Perfil(nome_perfil='Hóspede')

    perfis = [p_admin, p_recep, p_cama, p_hosp]
    db.session.add_all(perfis)
    db.session.commit() # Commit necessário para gerar os IDs dos perfis

    # 2. Criar Usuários (para testes)
    usuarios = [
        Usuario(nome_completo='Admin Chefe', email='admin@hotel.com', senha='1234', perfil_id=p_admin.id),
        Usuario(nome_completo='Ana Recepção', email='ana@hotel.com', senha='1234', perfil_id=p_recep.id),
        Usuario(nome_completo='Maria Limpeza', email='maria@hotel.com', senha='1234', perfil_id=p_cama.id)
    ]
    db.session.add_all(usuarios)
    db.session.commit()
    print("Usuários criados com senha '1234'")

    # 3. Criar Tipos de Quarto
    t_simples = TipoQuarto(nome_tipo='Simples', capacidade_maxima=2, preco_diaria_base=100.0)
    t_luxo = TipoQuarto(nome_tipo='Luxo', capacidade_maxima=4, preco_diaria_base=300.0)
    t_presidencial = TipoQuarto(nome_tipo='Suíte Presidencial', capacidade_maxima=8, preco_diaria_base=750.0)
    
    db.session.add_all([t_simples, t_luxo, t_presidencial])
    db.session.commit()

    # 4. Criar Quartos
    quartos = [
        Quarto(numero_quarto='101', status_limpeza='Sujo', id_tipo=t_simples.id_tipo),
        Quarto(numero_quarto='102', status_limpeza='Limpando', id_tipo=t_luxo.id_tipo),
        Quarto(numero_quarto='103', status_limpeza='Limpo', id_tipo=t_presidencial.id_tipo)
    ]
    db.session.add_all(quartos)
    db.session.commit()
    
    # 5. Criar Serviços
    servicos = [
        Servico(nome_servico='Minibar', preco=100.00),
        Servico(nome_servico='Lavanderia', preco=50.00),
        Servico(nome_servico='Café Extra', preco=10.00)
    ]
    db.session.add_all(servicos)
    db.session.commit()

    # 6. Criar Hóspedes
    hospedes = [
        Hospede(nome_completo='João Silva', documento='123456789', email='joao@email.com'),
        Hospede(nome_completo='Maria Souza', documento='987654321', email='maria@email.com'),
        Hospede(nome_completo='Carlos Pereira', documento='111222333', email='carlos@email.com')
    ]
    db.session.add_all(hospedes)
    db.session.commit() # Commit necessário para gerar IDs dos hóspedes

    # 7. Criar Reservas
    reservas = [
        Reserva(status_reserva='Pendente', data_checkin=date(2025,1,1), data_checkout=date(2025,1,5), valor_total=500.0, numero_quarto='101', id_hospede=hospedes[0].id_hospede),
        Reserva(status_reserva='Cancelada', data_checkin=date(2025,2,1), data_checkout=date(2025,2,4), valor_total=600.0, numero_quarto='102', id_hospede=hospedes[1].id_hospede),
        Reserva(status_reserva='Em Estadia', data_checkin=date(2025,3,1), data_checkout=date(2025,3,10), valor_total=1200.0, numero_quarto='103', id_hospede=hospedes[2].id_hospede)
    ]
    db.session.add_all(reservas)
    db.session.commit()