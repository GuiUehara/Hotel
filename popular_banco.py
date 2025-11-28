from database import db
from models import Perfil, TipoQuarto, Quarto, Servico, Hospede, Reserva, Usuario
from datetime import date

def popular_banco():
    if Perfil.query.first(): return

    print("--- Populando Banco com Regras de Negócio ---")

    # 1. Perfis
    p_admin = Perfil(nome_perfil='Administrador')
    p_recep = Perfil(nome_perfil='Recepcionista')
    p_cama = Perfil(nome_perfil='Camareira')
    p_hosp = Perfil(nome_perfil='Hóspede')
    db.session.add_all([p_admin, p_recep, p_cama, p_hosp])
    db.session.commit()

    # 2. Usuários (Login)
    u_admin = Usuario(nome_completo='Admin Chefe', email='admin@hotel.com', senha='1234', perfil_id=p_admin.id)
    u_recep = Usuario(nome_completo='Ana Recepção', email='ana@hotel.com', senha='1234', perfil_id=p_recep.id)
    u_cama = Usuario(nome_completo='Maria Limpeza', email='maria@hotel.com', senha='1234', perfil_id=p_cama.id)
    u_hosp = Usuario(nome_completo='João Hóspede', email='joao@hotel.com', senha='1234', perfil_id=p_hosp.id)
    
    db.session.add_all([u_admin, u_recep, u_cama, u_hosp])
    db.session.commit()

    # 3. Tipos de Quarto
    t_simples = TipoQuarto(nome_tipo='Simples', capacidade_maxima=2, preco_diaria_base=100.0)
    t_luxo = TipoQuarto(nome_tipo='Luxo', capacidade_maxima=4, preco_diaria_base=300.0)
    db.session.add_all([t_simples, t_luxo])
    db.session.commit()

    # 4. Quartos
    quartos = [
        Quarto(numero_quarto='101', status_limpeza='Sujo', id_tipo=t_simples.id_tipo),
        Quarto(numero_quarto='102', status_limpeza='Limpo', id_tipo=t_luxo.id_tipo)
    ]
    db.session.add_all(quartos)
    db.session.commit()

    # 5. Hóspedes (Dados Pessoais) e Vínculo com Usuário
    # IMPORTANTE: Vinculamos o hóspede João ao usuário u_hosp (id_usuario_sistema)
    h_joao = Hospede(nome_completo='João Silva', documento='12345', email='joao@hotel.com', id_usuario_sistema=u_hosp.id)
    db.session.add(h_joao)
    db.session.commit()

    # 6. Reservas
    r1 = Reserva(status_reserva='Confirmada', data_checkin=date(2025,10,1), data_checkout=date(2025,10,5), valor_total=400.0, numero_quarto='101', id_hospede=h_joao.id_hospede)
    db.session.add(r1)
    db.session.commit()

    print("Banco populado e Vínculos criados!")