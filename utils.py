import pandas as pd
from datetime import date, timedelta
from calendar import monthrange
from .models import Participante, Restricao

def gerar_escala(mes, ano):
    participantes = list(Participante.objects.all())

    if not participantes:
        df = pd.read_csv('nomes.csv')
        for nome in df['nome']:
            Participante.objects.create(nome=nome)
        participantes = list(Participante.objects.all())

    qtd_dias = monthrange(ano, mes)[1]
    data_inicial = date(ano, mes, 1)

    escala = []
    idx = 0
    for dia in range(qtd_dias):
        data_atual = data_inicial + timedelta(days=dia)
        while True:
            participante = participantes[idx % len(participantes)]
            restricoes = Restricao.objects.filter(participante=participante,
                                                  data_inicio__lte=data_atual,
                                                  data_fim__gte=data_atual)
            if restricoes.exists():
                idx += 1
                continue
            escala.append((data_atual, participante.nome))
            idx += 1
            break
    return escala
