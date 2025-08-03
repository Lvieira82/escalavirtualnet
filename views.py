from django.shortcuts import render
from django.http import FileResponse
from .models import Participante, Restricao
from .utils import gerar_escala
import pandas as pd
import io
import os
from datetime import datetime
import holidays

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

def escala_view(request):
    if request.method == 'POST':
        # Atualizar nomes do CSV
        if request.POST.get('acao') == 'atualizar_nomes':
            Participante.objects.all().delete()
            Restricao.objects.all().delete()
            df = pd.read_csv('nomes.csv')
            for nome in df['nome']:
                Participante.objects.create(nome=nome.strip())
            return render(request, 'escala/escala.html', {'mensagem': 'Nomes atualizados com sucesso!'})

        # Geração da escala e PDF
        mes = int(request.POST['mes'])
        ano = int(request.POST['ano'])

        nomes = request.POST.getlist('nome')
        datas_inicio = request.POST.getlist('data_inicio')
        datas_fim = request.POST.getlist('data_fim')

        Restricao.objects.all().delete()

        for nome, ini, fim in zip(nomes, datas_inicio, datas_fim):
            if nome.strip() and ini and fim:
                participante, _ = Participante.objects.get_or_create(nome=nome.strip())
                Restricao.objects.create(participante=participante, data_inicio=ini, data_fim=fim)

        escala = gerar_escala(mes, ano)

        # Caminho da logo
        logo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'static/logo_beic.png'))
        width, height = A4

        # Criar PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        # Estilos centralizados
        titulo_style = ParagraphStyle(
            'TituloCentro',
            parent=styles['Title'],
            alignment=TA_CENTER,
            fontSize=16,
            spaceAfter=5
        )
        subtitulo_style = ParagraphStyle(
            'SubtituloCentro',
            parent=styles['Normal'],
            alignment=TA_CENTER,
            fontSize=12,
            spaceAfter=4
        )

        # Cabeçalho centralizado
        elements.append(Spacer(1, 40))  # ou ajuste o valor conforme o necessário
        elements.append(Paragraph('<b>POLÍCIA MILITAR DA BAHIA</b>', titulo_style))
        elements.append(Paragraph('PRIMEIRO BATALHÃO DE ENSINO, INSTRUÇÃO E CAPACITAÇÃO', subtitulo_style))
        elements.append(Paragraph(f'ESCALA DE OFICIAL DE DIA DO 1º BEIC — MÊS: {mes:02d}/{ano}', subtitulo_style))
        elements.append(Spacer(1, 12))

        # Feriados
        br_feriados = holidays.Brazil(years=ano)

        # Montar dados da tabela
        dados_tabela = [['Data', 'Nome']]
        estilos_condicionais = []

        for idx, (data, nome) in enumerate(escala, start=1):
            dados_tabela.append([data.strftime('%d/%m/%Y'), nome])
            if data.weekday() >= 5 or data in br_feriados:
                estilos_condicionais.append(('BACKGROUND', (0, idx), (-1, idx), colors.lightgrey))

        tabela = Table(dados_tabela, colWidths=[100, 300])
        estilo_base = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ])
        for estilo in estilos_condicionais:
            estilo_base.add(*estilo)
        tabela.setStyle(estilo_base)
        elements.append(tabela)

        # Função para desenhar a logo no topo
        def desenhar_logo(canvas, doc):
            try:
                logo = ImageReader(logo_path)
                canvas.drawImage(
                    logo,
                    (width - 100) / 2,
                    height - 100,
                    width=100,
                    height=100,
                    preserveAspectRatio=True
                )
            except Exception as e:
                print("Erro ao carregar imagem:", e)

        doc.build(elements, onFirstPage=desenhar_logo)
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename='escala_oficial_1beic.pdf')

    return render(request, 'escala/escala.html')
