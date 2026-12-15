"""Export indépendant du contenu DOCX en PDF lorsque LibreOffice est indisponible.

Les polices et les retours à la ligne peuvent différer de Word.
"""
from pathlib import Path
from io import BytesIO
import html
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph as DocxParagraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.utils import ImageReader

root=Path(__file__).resolve().parent.parent
document=Document(root/'rapport/Compte_rendu_TP10.docx')
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold',r'C:\Windows\Fonts\arialbd.ttf'))
pdfmetrics.registerFont(TTFont('Consolas',r'C:\Windows\Fonts\consola.ttf'))
styles={
 'Normal':ParagraphStyle('normal',fontName='Arial',fontSize=10,leading=14,spaceAfter=6),
 'Heading 1':ParagraphStyle('h1',fontName='ArialBold',fontSize=15,leading=19,textColor=colors.HexColor('#087A46'),spaceBefore=14,spaceAfter=8,keepWithNext=True),
 'Heading 2':ParagraphStyle('h2',fontName='ArialBold',fontSize=12,leading=16,textColor=colors.HexColor('#087A46'),spaceBefore=9,spaceAfter=5,keepWithNext=True),
 'Caption':ParagraphStyle('caption',fontName='Arial',fontSize=8.5,leading=11,alignment=TA_CENTER,spaceAfter=10),
 'Code':ParagraphStyle('code',fontName='Consolas',fontSize=8.2,leading=11,leftIndent=12,spaceAfter=7),
 'Cover':ParagraphStyle('cover',fontName='ArialBold',fontSize=18,leading=25,alignment=TA_CENTER,spaceBefore=10,spaceAfter=12,textColor=colors.HexColor('#087A46')),
 'Center':ParagraphStyle('center',fontName='Arial',fontSize=10,leading=14,alignment=TA_CENTER,spaceAfter=6),
}
story=[]
for node in document.element.body:
 if node.tag==qn('w:p'):
  p=DocxParagraph(node,document); text=p.text
  for blip in node.xpath('.//a:blip'):
   rel=blip.get(qn('r:embed')); image=document.part.related_parts[rel].blob
   w,h=ImageReader(BytesIO(image)).getSize(); target=min(15*cm, w/h*7*cm)
   figure=Image(BytesIO(image),width=target,height=target*h/w,kind='proportional',hAlign='CENTER')
   figure.keepWithNext=True
   story.append(figure)
  if text.strip():
   name=p.style.name
   if any(r.font.name=='Consolas' for r in p.runs): name='Code'
   elif text=='COMPTE RENDU DU TP10': name='Cover'
   elif p.alignment==1 and name!='Caption': name='Center'
   s=styles.get(name,styles['Normal'])
   story.append(Paragraph(html.escape(text).replace('\n','<br/>'),s))
  elif not node.xpath('.//a:blip') and not node.xpath('.//w:br[@w:type="page"]'):
   story.append(Spacer(1,5))
  if node.xpath('.//w:br[@w:type="page"]'): story.append(PageBreak())
 elif node.tag==qn('w:tbl'):
  t=DocxTable(node,document)
  data=[[Paragraph(html.escape(c.text).replace('\n','<br/>'),styles['Normal']) for c in row.cells] for row in t.rows]
  tbl=Table(data,repeatRows=1,hAlign='LEFT',colWidths=[16.8*cm/len(data[0])]*len(data[0]))
  tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DDEFE4')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B8CFC2')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
  story.extend([tbl,Spacer(1,8)])

def footer(canvas, doc):
 canvas.setFont('Arial',8); canvas.setFillColor(colors.grey)
 canvas.drawCentredString(doc.pagesize[0]/2,1.2*cm,f'TP10 TALN  ·  EMSI     {doc.page}')

SimpleDocTemplate(str(root/'rapport/Compte_rendu_TP10.pdf'),pagesize=(21*cm,29.7*cm),leftMargin=2.1*cm,rightMargin=2.1*cm,topMargin=1.8*cm,bottomMargin=1.8*cm,title='TP10 — Classification de sentiment avec un LSTM').build(story,onFirstPage=footer,onLaterPages=footer)
print('PDF créé.')
