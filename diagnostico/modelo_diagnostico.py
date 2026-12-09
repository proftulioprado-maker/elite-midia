# MODELO de diagnóstico gratuito (exemplo preenchido com ebamm.com.br).
# Troque TODOS os textos, notas e números pelos do site analisado. Uso: python3 modelo_diagnostico.py "/caminho/Diagnostico - DOMINIO.pdf"
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

FD = "/usr/share/fonts/truetype/google-fonts/Poppins-"
for n in ["Regular", "Medium", "Bold", "Light"]:
    pdfmetrics.registerFont(TTFont("P-" + n, FD + n + ".ttf"))

DARK = HexColor("#1e2329")
DARK2 = HexColor("#262c33")
ORANGE = HexColor("#f5620a")
WHITE = HexColor("#ffffff")
LIGHT = HexColor("#f4f5f7")
GRAY = HexColor("#6b7280")
TEXT = HexColor("#1f2933")
GREEN = HexColor("#16a34a")
AMBER = HexColor("#d97706")
RED = HexColor("#dc2626")
import os
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "marca", "logo-elite-horizontal.png")

W, H = A4
M = 48
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/Diagnostico - exemplo.pdf"
c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle("Diagnóstico gratuito – ebamm.com.br")
c.setAuthor("Equipe Elite Digital Pro")

body = ParagraphStyle("b", fontName="P-Regular", fontSize=10, leading=15, textColor=TEXT)
small = ParagraphStyle("s", parent=body, fontSize=9, leading=13, textColor=GRAY)


def para(text, x, y, w, style=body):
    p = Paragraph(text, style)
    _, h = p.wrap(w, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def header(title):
    c.setFillColor(DARK)
    c.rect(0, H - 80, W, 80, fill=1, stroke=0)
    c.drawImage(LOGO, M, H - 64, width=150, height=46, mask="auto", preserveAspectRatio=True)
    c.setFillColor(WHITE)
    c.setFont("P-Medium", 10)
    c.drawRightString(W - M, H - 44, title)
    c.setFillColor(ORANGE)
    c.rect(0, H - 84, W, 4, fill=1, stroke=0)


def footer(n):
    c.setFillColor(GRAY)
    c.setFont("P-Regular", 8)
    c.drawString(M, 28, "Equipe Elite Digital Pro  •  elitedigitalpro.com.br  •  WhatsApp (11) 98380-5151")
    c.drawRightString(W - M, 28, f"{n}/3")


# ---------- Página 1: capa + resumo ----------
c.setFillColor(DARK)
c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ORANGE)
c.circle(W + 40, H + 20, 230, fill=1, stroke=0)
c.setFillColor(DARK)
c.circle(W + 40, H + 20, 222, fill=1, stroke=0)
c.drawImage(LOGO, M, H - 120, width=220, height=67, mask="auto", preserveAspectRatio=True)
c.setFillColor(ORANGE)
c.setFont("P-Medium", 12)
c.drawString(M, H - 220, "DIAGNÓSTICO GRATUITO DE SITE")
c.setFillColor(WHITE)
c.setFont("P-Bold", 38)
c.drawString(M, H - 270, "ebamm.com.br")
c.setFont("P-Regular", 12)
c.setFillColor(HexColor("#c9ced6"))
c.drawString(M, H - 296, "EBAMM Locações e Serviços  •  Uberaba (MG)")
c.drawString(M, H - 314, "Análise feita em 09/12/2026")

# nota
c.setFillColor(DARK2)
c.roundRect(M, H - 470, W - 2 * M, 120, 14, fill=1, stroke=0)
c.setFillColor(ORANGE)
c.setFont("P-Bold", 54)
c.drawString(M + 26, H - 440, "6,5")
c.setFont("P-Medium", 14)
c.drawString(M + 120, H - 412, "/ 10")
c.setFillColor(WHITE)
c.setFont("P-Medium", 12)
c.drawString(M + 26, H - 460, "Nota geral (avaliação da equipe)")
txt = ("Site seguro, técnico e bem indexado, mas que <b>não convida o visitante a pedir orçamento</b>: "
       "falta botão de WhatsApp, o topo não diz com clareza o que a empresa resolve e a prova social está incompleta.")
para(txt, M + 200, H - 372, W - 2 * M - 220, ParagraphStyle("w", parent=body, textColor=WHITE, fontSize=10.5, leading=16))

# placar
c.setFillColor(WHITE)
c.setFont("P-Bold", 14)
c.drawString(M, H - 515, "Medição no celular (Google PageSpeed)")
cards = [("Desempenho", "85"), ("Acessibilidade", "90"), ("Boas práticas", "100"), ("SEO técnico", "100")]
cw = (W - 2 * M - 3 * 12) / 4
for i, (lab, val) in enumerate(cards):
    x = M + i * (cw + 12)
    c.setFillColor(DARK2)
    c.roundRect(x, H - 610, cw, 80, 10, fill=1, stroke=0)
    c.setFillColor(GREEN if int(val) >= 90 else AMBER)
    c.setFont("P-Bold", 28)
    c.drawCentredString(x + cw / 2, H - 575, val)
    c.setFillColor(HexColor("#c9ced6"))
    c.setFont("P-Regular", 9)
    c.drawCentredString(x + cw / 2, H - 598, lab)
para("Tempo até o conteúdo principal aparecer no celular (LCP): <b>3,7 s</b> (o Google recomenda até 2,5 s). "
     "Primeiro conteúdo visível: 2,2 s. Layout estável (CLS 0). Certificado de segurança (HTTPS) válido.",
     M, H - 630, W - 2 * M, ParagraphStyle("w2", parent=body, textColor=HexColor("#c9ced6"), fontSize=9.5, leading=14))
c.setFillColor(HexColor("#8b93a0"))
c.setFont("P-Regular", 8)
c.drawString(M, 28, "Equipe Elite Digital Pro  •  elitedigitalpro.com.br")
c.drawRightString(W - M, 28, "1/3")
c.showPage()

# ---------- Página 2: o que está bom + o que melhorar ----------
header("Diagnóstico • ebamm.com.br")
y = H - 112
c.setFillColor(TEXT)
c.setFont("P-Bold", 15)
c.drawString(M, y, "O que já está bom")
y -= 14
goods = [
    "<b>Segurança e confiança técnica:</b> HTTPS válido, CNPJ no rodapé, telefone e e-mail clicáveis, domínio registrado desde 2009.",
    "<b>SEO técnico em ordem:</b> nota 100 no PageSpeed, com meta description que descreve os serviços.",
    "<b>Serviços explicados:</b> pintura industrial, tratamento de superfície, jateamento, pintura eletrostática e locação de andaime Roll aparecem logo no início.",
    "<b>Tempo de mercado em destaque:</b> o selo de 20 anos transmite solidez.",
]
for g in goods:
    c.setFillColor(GREEN)
    c.circle(M + 5, y - 9, 3.5, fill=1, stroke=0)
    y = para(g, M + 16, y, W - 2 * M - 16) - 4

y -= 16
c.setFillColor(TEXT)
c.setFont("P-Bold", 15)
c.drawString(M, y, "Os 5 pontos que mais importam melhorar")
y -= 16
items = [
    ("Falta um caminho direto para pedir orçamento", "ALTO",
     "Não há botão de WhatsApp, formulário nem chamada de destaque na página inicial; o único caminho é o menu \"Contato\". Quem chega pelo Google tende a voltar e chamar o concorrente.",
     "Botão fixo de WhatsApp com mensagem pronta (\"Quero um orçamento de pintura industrial\") e um botão \"Solicitar orçamento\" no topo."),
    ("O topo não diz o que a empresa resolve", "ALTO",
     "O título principal é \"Bem-vindo à EBAMM!\", genérico. A palavra \"Assessoria\" pode passar a ideia de consultoria, e não de execução.",
     "Título direto, ex.: \"Pintura industrial e andaimes em Uberaba e Triângulo Mineiro\", com subtítulo de 1 linha sobre o diferencial."),
    ("Prova social incompleta", "MÉDIO",
     "Os logos de clientes não têm nome e levam a links vazios (\"#\"). Não há depoimentos, obras realizadas nem números.",
     "Nomear os clientes, trazer 3 obras com fotos de antes/depois e 2 ou 3 depoimentos curtos."),
    ("Título da aba e presença local", "MÉDIO",
     "O título que aparece no Google e na aba é só \"Ebamm\". O endereço não aparece no texto do site.",
     "Título com serviço + cidade (ex.: \"Pintura Industrial e Andaimes em Uberaba | EBAMM\") e endereço completo no rodapé, ligado ao Google Meu Negócio."),
    ("Velocidade no celular", "MÉDIO",
     "O conteúdo principal leva 3,7 s para aparecer no celular. O PageSpeed aponta arquivos que bloqueiam o carregamento (economia estimada de 1,2 s) e imagens que podem ser otimizadas (0,6 s).",
     "Comprimir imagens (formato WebP), adiar scripts e remover CSS não usado."),
]
for title, level, prob, fix in items:
    col = RED if level == "ALTO" else AMBER
    c.setFillColor(LIGHT)
    p1 = Paragraph(f"<b>{title}</b>", ParagraphStyle("t", parent=body, fontSize=11, leading=15))
    p2 = Paragraph(prob, small)
    p3 = Paragraph(f"<font color='#f5620a'><b>Recomendação:</b></font> {fix}", body)
    bw = W - 2 * M - 28
    h1 = p1.wrap(bw - 60, 500)[1]
    h2 = p2.wrap(bw, 500)[1]
    h3 = p3.wrap(bw, 500)[1]
    bh = h1 + h2 + h3 + 24
    c.roundRect(M, y - bh, W - 2 * M, bh, 8, fill=1, stroke=0)
    c.setFillColor(col)
    c.rect(M, y - bh, 4, bh, fill=1, stroke=0)
    c.roundRect(W - M - 62, y - 22, 52, 16, 8, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("P-Bold", 8)
    c.drawCentredString(W - M - 36, y - 17, level)
    yy = y - 10
    p1.drawOn(c, M + 16, yy - h1); yy -= h1 + 4
    p2.drawOn(c, M + 16, yy - h2); yy -= h2 + 6
    p3.drawOn(c, M + 16, yy - h3)
    y -= bh + 7
footer(2)
print("y final p2:", y)
c.showPage()

# ---------- Página 3: próximo passo ----------
header("Diagnóstico • ebamm.com.br")
y = H - 130
c.setFillColor(TEXT)
c.setFont("P-Bold", 18)
c.drawString(M, y, "Resumo em uma frase")
y = para("O site da EBAMM já é seguro e tecnicamente bem feito. O que falta é transformá-lo em um "
         "<b>gerador de orçamentos</b>: deixar claro no topo o que a empresa faz e onde atua, mostrar quem já confia nela "
         "e oferecer um caminho de um clique até o WhatsApp.", M, y - 14, W - 2 * M,
         ParagraphStyle("r", parent=body, fontSize=11.5, leading=18)) - 30
c.setFillColor(DARK)
c.roundRect(M, y - 190, W - 2 * M, 190, 14, fill=1, stroke=0)
c.setFillColor(ORANGE)
c.setFont("P-Bold", 18)
c.drawString(M + 26, y - 44, "Próximo passo")
para("A equipe da Elite Digital Pro pode aplicar essas melhorias ou criar uma nova página focada em orçamentos, "
     "e também cuidar do Google Meu Negócio para a EBAMM aparecer para quem pesquisa esses serviços em Uberaba e região.",
     M + 26, y - 60, W - 2 * M - 52, ParagraphStyle("n", parent=body, textColor=WHITE, fontSize=11, leading=17))
c.setFillColor(ORANGE)
c.roundRect(M + 26, y - 168, 300, 40, 20, fill=1, stroke=0)
c.setFillColor(WHITE)
c.setFont("P-Bold", 12)
c.drawCentredString(M + 176, y - 153, "WhatsApp (11) 98380-5151")
y -= 230
para("Como fizemos esta análise: leitura da página inicial do site em 09/12/2026 e medição no celular com o Google PageSpeed Insights "
     "na mesma data. A nota geral é uma avaliação da equipe com base nesses critérios. Resultados de velocidade variam a cada medição.",
     M, y, W - 2 * M, small)
c.setFillColor(GRAY)
c.setFont("P-Medium", 10)
c.drawString(M, 90, "Equipe Elite Digital Pro")
footer(3)
c.showPage()
c.save()
print("ok")
