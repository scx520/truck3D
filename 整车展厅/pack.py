"""Build the self-contained, file://-compatible viewer. Run from the project folder."""
import io,gzip,base64,json,subprocess,os,sys
from PIL import Image
from pathlib import Path
D=Path(__file__).resolve().parent
os.chdir(D)
modules=Path(os.getenv('TRUCK_MODULES','/opt/truck-dev/web/node_modules'))
frames=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/tractor-frames')
import tempfile,shutil
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp)/'node_modules').symlink_to(modules,target_is_directory=True)
    shutil.copy('viewer.js',tmp)
    bundle=subprocess.check_output(['node',str(modules/'.bin/rolldown'),'viewer.js','--format','iife','--minify'],cwd=tmp,text=True)
if len(bundle)<200000:raise RuntimeError('Three.js not bundled')
def code(x):return base64.b64encode(x).decode()
def webp(p,q,w):
    out=io.BytesIO()
    with Image.open(p) as im:
        im.thumbnail((w,w))
        im.convert('RGB').save(out,format='WEBP',quality=q,method=3)
    return code(out.getvalue())
pics=sorted(D.glob('0?-*.png'))
data={'shots':[webp(f,95,2560) for f in pics],'blurs':[webp(f,60,40) for f in pics],
      'model':code(gzip.compress(Path('HOWO-Web.glb').read_bytes(),compresslevel=3))}
data['frames']=[webp(frames/f'{j:03}.png',88,1152) for j in range(157)]
script='/*\n'+(modules/'three/LICENSE').read_text()+'*/\n'+bundle
html=Path('viewer.html').read_text().replace('__PAYLOAD__',json.dumps(data,separators=(',',':'))).replace('__SCRIPT__',script.replace('</script','<\\/script'))
Path('中国重汽-整车展厅.html').write_text(html)
