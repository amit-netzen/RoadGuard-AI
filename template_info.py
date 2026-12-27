from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
d=Document(r'G:\Project_Report_Template.docx')
els=list(d._element.body)
P={i:Paragraph(e,d) for i,e in enumerate(els) if e.tag==qn('w:p')}
T={i:Table(e,d) for i,e in enumerate(els) if e.tag==qn('w:tbl')}
if __name__=='__main__':
 for i,p in P.items():
  if (72<=i<=240 and not p.text.startswith('[')) or p.style.name.startswith('Heading') or 'w:sectPr' in p._p.xml or 'w:type="page"' in p._p.xml or p._p.xpath('.//w:drawing'):print(i,p.style.name,ascii(p.text[:47]),'B' if 'w:type="page"' in p._p.xml else '')
 for i,t in T.items():print(i,len(t.rows),len(t.columns),ascii([c.text[:170] for c in t.rows[0].cells]))
 print(ascii(P[17].text),len(d.sections))
