from engine import *
b=io.BytesIO()
Image.new('RGB',(800,500)).save(b,'PNG')
r=detect(load(),b.getvalue(),.35)
print(r[1:],len(report(*r[:2],'test','test')))
class Fixture:
    def run(self,*args):
        return [np.array([[[320,320,160,80,.91,0,0],[320,320,160,80,.85,0,0],[100,240,50,50,0,0,.8]]],np.float32).transpose(0,2,1)]
r=detect(Fixture(),b.getvalue(),.35)
print(r[1:])
assert len(r[1])==2 and r[2]==5
from streamlit.testing.v1 import AppTest
app=AppTest.from_file('app.py').run(timeout=30)
assert not app.exception
assert app.title and app.title[0].value=='Road surface inspection'
app.radio[0].set_value('Try a sample').run(timeout=30)
assert not app.exception and app.metric[0].value=='1'
app.selectbox[0].select('Crack · 222').run(timeout=30)
assert not app.exception and app.metric[1].value=='1'
print('Sample tests passed')
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
with TemporaryDirectory() as folder:
    dbfile=Path(folder)/'test.db'
    script=Path('app.py').read_text(encoding='utf8').replace("'survey.db'",repr(str(dbfile)))
    ui=AppTest.from_string(script).run(timeout=30)
    photo=Path('samples/India_000278.jpg').read_bytes()
    ui.get('file_uploader')[0].upload('road.jpg',photo,'image/jpeg').run(timeout=30)
    assert not ui.exception and ui.metric[0].value=='1'
    ui.checkbox[0].check().run(timeout=30)
    ui.number_input[0].set_value(28.45)
    ui.number_input[1].set_value(77.02)
    ui.run(timeout=30)
    for _ in range(2):
        ui.button[0].click().run(timeout=30)
        assert not ui.exception and ui.success
    con=sqlite3.connect(dbfile)
    assert con.execute('select count(*),potholes,lat,lon from inspections').fetchone()==(1,1,28.45,77.02)
    con.close()
    assert len(ui.get('download_button'))==2
    print('Upload, map, duplicate save and download controls passed')
