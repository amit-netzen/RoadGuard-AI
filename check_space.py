import os,sys,zipfile,shutil,tempfile
from pathlib import Path
from streamlit.testing.v1 import AppTest
with tempfile.TemporaryDirectory() as root:
 shutil.copytree('hf-space',root,dirs_exist_ok=True)
 os.chdir(root)
 sys.path.insert(0,root)
 zipfile.ZipFile('samples.zip').extractall()
 a=AppTest.from_file(str(Path(root)/'app.py'),default_timeout=100).run()
 assert not a.exception,a.exception
 print([x.options for x in a.selectbox][:2],flush=True)
 a.run()
 assert not a.exception
 assert 'survey_bytes' in a.session_state and not (Path(root)/'survey.db').exists()
 print('PASS')
 os.chdir(Path(__file__).resolve().parent)

