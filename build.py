import zipfile, shutil, os, sys
src_ipa, romfs, vh_zip, out = sys.argv[1:5]
with zipfile.ZipFile(vh_zip) as z:
    name=[n for n in z.namelist() if n.endswith('Data/data.unity3d')][0]
    with z.open(name) as f, open('/tmp/data.unity3d','wb') as o:
        shutil.copyfileobj(f,o,1024*1024)
with zipfile.ZipFile(src_ipa) as zin, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zout:
    for item in zin.infolist():
        if item.filename=='Payload/DmIOS.app/romfs.id': continue
        zout.writestr(item, zin.read(item.filename))
    zout.write(romfs,'Payload/DmIOS.app/romfs.img')
    zout.writestr('Payload/DmIOS.app/mods/000/','')
    zout.writestr('Payload/DmIOS.app/mods/000/Data/','')
    zout.write('/tmp/data.unity3d','Payload/DmIOS.app/mods/000/Data/data.unity3d')
print(os.path.getsize(out))
