import pypdfium2 as pdf
from PIL import Image
d=pdf.PdfDocument('Submission/RoadGuard-KCC.pdf')
out=Image.new('RGB',(900,240*((len(d)+4)//5)),'#aaa')
for i,p in enumerate(d):
 s=p.get_textpage().get_text_range()
 print(i+1,len(s),ascii(s[:24]),ascii(s[-25:]))
 out.paste(p.render(scale=.29).to_pil(),(i%5*180,i//5*240))
out.save('pages.jpg')
