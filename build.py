import zipfile, os, sys, json, base64, glob, subprocess, hashlib
msg = subprocess.run(['git','log','-1','--pretty=%B'],capture_output=True,text=True).stdout
if 'hades-v8-link' in msg:
    print('link commit, stop'); sys.exit(1)
b64 = b''.join(open(p,'rb').read() for p in sorted(glob.glob('hades-patch-v8.zip.b64.part*')))
open('hades-patch-v8.zip','wb').write(base64.b64decode(b64))
patch = {}
with zipfile.ZipFile('hades-patch-v8.zip') as zp:
    meta = json.loads(zp.read('zip-meta.json'))
    for n in zp.namelist():
        if n != 'zip-meta.json':
            patch['Payload/Game.iOS.Netflix.app/'+n] = zp.read(n)
print('patch files', len(patch), flush=True)
assert len(patch) == 105, len(patch)
url = 'https://drive.usercontent.google.com/download?id=1OmALIo5YAHK7mu0eCwkHkhlV5KBvgiP_&export=download&confirm=t'
subprocess.run(['curl','-fL','--retry','5','-o','Hades-orig.ipa',url],check=True)
print('orig size', os.path.getsize('Hades-orig.ipa'), flush=True)
zin = zipfile.ZipFile('Hades-orig.ipa')
with zipfile.ZipFile('Hades-VietHoa-Bear-v8.ipa','w',zipfile.ZIP_DEFLATED,compresslevel=6) as out:
    for name,dt,ct,ea,cs in meta:
        data = patch.get(name)
        if data is None: data = zin.read(name)
        zi = zipfile.ZipInfo(name,tuple(dt)); zi.compress_type=ct; zi.external_attr=ea; zi.create_system=cs
        out.writestr(zi,data)
os.remove('Hades-orig.ipa')
z = zipfile.ZipFile('Hades-VietHoa-Bear-v8.ipa')
assert z.testzip() is None
help_pl = z.read('Payload/Game.iOS.Netflix.app/Content/Game/Text/pl/HelpText.pl.sjson').decode('utf-8')
for s in ['Việt Hoá Bởi Bear','Tuỳ Chọn','Cài Đặt','Chạm Hai Lần Để Chọn','Đòn Thần Thánh','KHÔNG CÓ LỐI THOÁT']:
    assert s in help_pl, s
help_en = z.read('Payload/Game.iOS.Netflix.app/Content/Game/Text/en/HelpText.en.sjson').decode('utf-8')
for s in ['Cài Đặt','Điều Khiển','Chạm Hai Lần Để Chọn','Đòn Thần Thánh']:
    assert s in help_en, s
assert help_en.count('Id = "') == 3717
assert help_pl.count('Id = "') == 3195
lang = z.read('Payload/Game.iOS.Netflix.app/Content/Game/Text/Languages.sjson').decode('utf-8')
assert 'Tiếng Việt' in lang and 'Ngôn Ngữ' in lang
macro = z.read('Payload/Game.iOS.Netflix.app/Content/Game/Text/pl/MacroText.pl.sjson').decode('utf-8')
assert 'Ân Huệ Của Athena' in macro and 'Bô - ran' not in macro
size = os.path.getsize('Hades-VietHoa-Bear-v8.ipa')
h = hashlib.md5()
with open('Hades-VietHoa-Bear-v8.ipa','rb') as f:
    for c in iter(lambda:f.read(1<<20),b''): h.update(c)
md5 = h.hexdigest()
print('v8 size', size, 'md5', md5, flush=True)
link = ''
for attempt in range(3):
    r = subprocess.run(['curl','-sS','--max-time','5400','-F','file=@Hades-VietHoa-Bear-v8.ipa','https://upload.gofile.io/uploadfile'],capture_output=True,text=True)
    print('gofile attempt', attempt, r.stdout[:500], r.stderr[:200], flush=True)
    try:
        d = json.loads(r.stdout); data = d.get('data') or {}
        if data.get('downloadPage') and int(data.get('size',size)) == size:
            link = data['downloadPage']; break
    except Exception as e:
        print('parse err', e)
assert link.startswith('https://gofile.io/d/'), link
open('hades-v8-link.txt','w').write(f'{link}\nsize={size}\nmd5={md5}\n')
subprocess.run(['git','config','user.email','actions@github.com'],check=True)
subprocess.run(['git','config','user.name','github-actions'],check=True)
subprocess.run(['git','add','hades-v8-link.txt'],check=True)
subprocess.run(['git','commit','-m','hades-v8-link '+link],check=True)
subprocess.run(['git','push','origin','HEAD:main'],check=True)
print('LINK', link)
sys.exit(1)
