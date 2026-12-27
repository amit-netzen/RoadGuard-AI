from pathlib import Path
import time, re, csv, sys, os
os.chdir(Path(__file__).resolve().parent)
log=Path('large-train.log')
results=Path('runs/india_50/results.csv')
def show():
    if not log.exists():
        print('Waiting for large-train.log')
        return
    with log.open('rb') as f:
        f.seek(max(0,log.stat().st_size-262144))
        lines=f.read().decode('utf8','replace').splitlines()
    print('RoadGuard AI    |    YOLO11n training\n')
    for line in reversed(lines):
        m=re.search(r'(\d+)/50\s+.*?640:\s*(\d+)%.*?(\d+)/600\b',line)
        if m:
            epoch,pct,batch=map(int,m.groups())
            print(f'Epoch {epoch} of 50    |    Batch {batch} of 600')
            print(f'Current epoch   [{"#"*(pct//5):<20}] {pct}%')
            print(f'Overall training batches   {((epoch-1)+batch/600)*2:.2f}%')
            break
    if results.exists():
        with results.open() as f: rows=list(csv.DictReader(f))
        if rows:
            row={k.strip():v for k,v in rows[-1].items() if k}
            print('\nLast validated epoch:',row.get('epoch'))
            for k,v in row.items():
                if k.startswith('metrics/'): print(k[8:],v)
    age=int(time.time()-log.stat().st_mtime)
    print(f'\nLog updated {age} seconds ago')
    if age>120: print('No recent updates. Check for completion, sleep or errors.')
    if lines: print('Latest:',re.sub(r'\x1b\[[0-9;]*[A-Za-z]','',lines[-1]).strip().encode('ascii','ignore').decode())
    err=Path('large-error.log')
    if err.exists() and err.stat().st_size:
        print('Latest stderr:',err.read_text(errors='replace').splitlines()[-1][:200])
    print('\nRefreshes every 5 seconds. Closing this viewer does not stop training.')
try:
    while True:
        if '--once' not in sys.argv: os.system('cls')
        show()
        if '--once' in sys.argv: break
        time.sleep(5)
except KeyboardInterrupt: pass
