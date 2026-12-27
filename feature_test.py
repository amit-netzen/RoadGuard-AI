from streamlit.testing.v1 import AppTest
from pathlib import Path
import tempfile,cv2
def check(ui):
    ui.run(timeout=90)
    assert not ui.exception,ui.exception
with tempfile.TemporaryDirectory() as folder:
    script=Path('app.py').read_text(encoding='utf8').replace("'survey.db'",repr(str(Path(folder)/'sandbox.db')))
    ui=AppTest.from_string(script)
    check(ui)
    ui.button[0].click()
    check(ui)
    assert ui.metric[0].value=='1'
    ui.radio[1].set_value('Before / after')
    check(ui)
    ui.get('file_uploader')[0].upload('after.jpg',Path('samples/India_000222.jpg').read_bytes(),'image/jpeg')
    check(ui)
    assert any('before photo' in x.value for x in ui.caption)
    for j in (278,222):
        ui.selectbox[0].select('Pothole · 278' if j==278 else 'Crack · 222')
        ui.checkbox[0].check()
        check(ui)
        ui.number_input[0].set_value(28+j/1000)
        ui.number_input[1].set_value(77+j/1000)
        ui.button[0].click()
        check(ui)
    next(r for r in ui.radio if r.label=='Location layer').set_value('Damage heatmap')
    check(ui)
    print('Heatmap and before/after passed')
    path=Path(folder)/'test.avi'
    w=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'MJPG'),2.,(720,720))
    for _ in range(4): w.write(cv2.resize(cv2.imread('samples/India_000278.jpg'),(720,720)))
    w.release()
    next(f for f in ui.get('file_uploader') if 'MP4' in f.label).upload('test.avi',path.read_bytes(),'video/avi')
    check(ui)
    next(b for b in ui.button if b.label=='Analyze video').click()
    check(ui)
    assert any(m.value=='2 / 2' for m in ui.metric)
    print('Video upload and analysis passed')
