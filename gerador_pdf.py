import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def exportar_ficha_tecnica(caminho_arquivo, prod, compativeis, pasta_imagens):
    """
    Gera um PDF estilizado com os detalhes do produto e seus compatíveis.
    prod: tupla (id, modelo, classe, categoria, tecnologia, frequencia, descricao, imagem, fab_id, fab_nome)
    """
    doc = SimpleDocTemplate(caminho_arquivo, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    story = []
    styles = getSampleStyleSheet()
    
    # Cores JFL
    cor_primaria = colors.HexColor('#fdb913') # Amarelo
    cor_secundaria = colors.HexColor('#3e403f') # Cinza Escuro

    # Estilos customizados
    style_title = ParagraphStyle('TitleCustom', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=22, textColor=cor_secundaria, spaceAfter=10)
    style_subtitle = ParagraphStyle('Subtitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=12, textColor=colors.gray, spaceAfter=20)
    style_section = ParagraphStyle('Section', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=14, textColor=cor_secundaria, spaceAfter=10, spaceBefore=20)
    style_body = ParagraphStyle('BodyCustom', parent=styles['Normal'], fontName='Helvetica', fontSize=10, textColor=colors.black, spaceAfter=10, leading=14)
    
    # Header: Titulo
    modelo = prod[1] or "Sem Modelo"
    categoria = prod[3] or "Sem Categoria"
    
    story.append(Paragraph(modelo.upper(), style_title))
    story.append(Paragraph(f"Categoria: {categoria}", style_subtitle))
    story.append(HRFlowable(width='100%', color=cor_primaria, thickness=2, spaceAfter=20))
    
    # Bloco superior: Imagem (Esquerda) + Informacoes (Direita)
    caminho_img = prod[7]
    img_flowable = None
    
    if caminho_img:
        img_real = caminho_img
        if not os.path.exists(img_real):
            img_real = os.path.join(pasta_imagens, os.path.basename(caminho_img))
        
        if os.path.exists(img_real):
            try:
                # Usa imagem com bounding box maxima
                img_flowable = RLImage(img_real, width=6*cm, height=6*cm, kind='proportional')
            except:
                img_flowable = Paragraph("Imagem Indisponível", styles['Normal'])
    
    if not img_flowable:
        img_flowable = Paragraph("Imagem Indisponível", styles['Normal'])

    # Tabela de atributos (Direita)
    attr_data = [
        [Paragraph("<b>Classe:</b>", style_body), Paragraph(prod[2] or "-", style_body)],
        [Paragraph("<b>Tecnologia:</b>", style_body), Paragraph(prod[4] or "-", style_body)],
        [Paragraph("<b>Frequência:</b>", style_body), Paragraph(prod[5] or "-", style_body)]
    ]
    
    table_attr = Table(attr_data, colWidths=[3*cm, 7*cm])
    table_attr.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.lightgrey)
    ]))
    
    # Criar uma tabela maior para colocar Imagem e Atributos lado a lado
    top_block = Table([[img_flowable, table_attr]], colWidths=[7*cm, 10*cm])
    top_block.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (1,0), (1,0), 20)
    ]))
    
    story.append(top_block)
    story.append(Spacer(1, 20))
    
    # Descricao
    descricao = prod[6] or "Nenhuma descrição detalhada disponível."
    story.append(Paragraph("DESCRIÇÃO", style_section))
    # Trocar quebras de linha normais pelo padrao XML do reportlab
    desc_formatada = descricao.replace('\n', '<br/>')
    story.append(Paragraph(desc_formatada, style_body))
    
    story.append(Spacer(1, 20))
    
    # Equipamentos Compativeis
    if compativeis:
        story.append(Paragraph("EQUIPAMENTOS COMPATÍVEIS", style_section))
        
        comp_data = []
        # Header da tabela
        comp_data.append([
            Paragraph("<b>Imagem</b>", style_body),
            Paragraph("<b>Modelo</b>", style_body),
            Paragraph("<b>Categoria</b>", style_body),
            Paragraph("<b>Notas Técnicas</b>", style_body)
        ])
        
        for comp in compativeis:
            # comp: p.id, p.modelo, p.categoria, p.imagem, c.notas_tecnicas
            c_modelo = comp[1]
            c_cat = comp[2]
            c_img_path = comp[3]
            c_notas = comp[4] or "-"
            
            c_img_flowable = Paragraph("-", style_body)
            if c_img_path:
                c_img_real = c_img_path
                if not os.path.exists(c_img_real):
                    c_img_real = os.path.join(pasta_imagens, os.path.basename(c_img_path))
                if os.path.exists(c_img_real):
                    try:
                        c_img_flowable = RLImage(c_img_real, width=2*cm, height=2*cm, kind='proportional')
                    except: pass
            
            comp_data.append([
                c_img_flowable,
                Paragraph(c_modelo, style_body),
                Paragraph(c_cat, style_body),
                Paragraph(c_notas, style_body)
            ])
            
        t_comp = Table(comp_data, colWidths=[2.5*cm, 5*cm, 4*cm, 5.5*cm])
        t_comp.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), cor_secundaria),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.lightgrey),
            ('BOX', (0,0), (-1,-1), 0.25, colors.lightgrey),
            ('BOTTOMPADDING', (0,0), (-1,-1), 10),
            ('TOPPADDING', (0,0), (-1,-1), 10),
        ]))
        
        story.append(t_comp)
    else:
        story.append(Paragraph("Nenhum equipamento compatível cadastrado para este produto.", style_body))
        
    doc.build(story)
