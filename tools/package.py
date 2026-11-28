"""Pacote de entrega sem backups ou arquivos privados."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,hashlib
root=Path(__file__).resolve().parent.parent
manifest={str(p.relative_to(root)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted((root/'firmware').glob('*.py'))}
(root/'docs/firmware-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
files=[root/'README.md']
for folder in ('firmware','tests','tools','docs','output/pdf','output/imagens'):
    files.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
out=root/'entrega/Robo_ESP32_Dabble_2026-11-28.zip'
out.parent.mkdir(parents=True,exist_ok=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in sorted(files):z.write(p,str(p.relative_to(root)).replace('\\','/'))
print(out)
