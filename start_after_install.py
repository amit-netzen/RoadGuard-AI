from pathlib import Path
import time, subprocess,sys
log=Path('training-install.log')
for _ in range(240):
    status=log.read_text(errors='replace')
    if 'Successfully installed' in status: break
    if 'ERROR:' in status: raise RuntimeError(status[-500:])
    time.sleep(5)
else: raise TimeoutError('Check training-install.log')
raise SystemExit(subprocess.call([sys.executable,'-u','train_yolo.py']))
