from pathlib import Path
import hashlib,zipfile
root=Path(__file__).resolve().parents[1]
files=[root/p for p in ('Gensokyo.html','Gensokyo.blend','README.md','requirements.txt','.gitignore')]
for folder in ['data','docs','src','inputs','preview']:
 files.extend(sorted(p for p in (root/folder).rglob('*') if p.is_file() and 'hubs' not in p.parts and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt'))
def digest(raw):return hashlib.sha256(raw).hexdigest()
checksums={p.relative_to(root).as_posix():digest(p.read_bytes()) for p in files}
manifest=root/'docs/SHA256SUMS.txt'
manifest.write_text(''.join(f'{v}  {k}\n' for k,v in checksums.items()),encoding='utf-8')
path=root.parent/'Gensokyo-WorldMap-v3.6.zip'
with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for p in files+[manifest]:
  z.write(p,'WorldMap_v36/'+p.relative_to(root).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix in ('.png','.blend') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(path) as z:
 assert len(z.namelist())==len(checksums)+1
 for key,h in checksums.items():assert digest(z.read('WorldMap_v36/'+key))==h,key
 assert z.read('WorldMap_v36/docs/SHA256SUMS.txt')==manifest.read_bytes()
 print(path.name,path.stat().st_size,len(z.namelist()),'verified')
