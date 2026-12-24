import subprocess,sys,zipfile,os,glob,traceback
def push(files,msg):
    subprocess.run(["git","config","user.email","actions@github.com"]);subprocess.run(["git","config","user.name","actions"])
    subprocess.run(["git","checkout","-B","ninesols-probe"])
    subprocess.run(["git","add","-f"]+files);subprocess.run(["git","commit","-m",msg])
    subprocess.run(["git","push","-f","origin","ninesols-probe"])
try:
    subprocess.check_call([sys.executable,"-m","pip","install","-q","-U","gallery-dl","UnityPy"])
    subprocess.check_call(["gallery-dl","-d","ns-src","https://gofile.io/d/yh47wVeC"])
    ipa=glob.glob("ns-src/**/*.ipa",recursive=True)[0]
    z=zipfile.ZipFile(ipa)
    name=[n for n in z.namelist() if n.endswith("Data/data.unity3d")][0]
    with z.open(name) as f, open("/tmp/data.unity3d","wb") as o:
        import shutil; shutil.copyfileobj(f,o,8*1024*1024)
    from UnityPy.files import BundleFile
    from UnityPy.streams import EndianBinaryReader
    with open("/tmp/data.unity3d","rb") as f:
        bf=BundleFile(EndianBinaryReader(f.read(64*1024*1024)),"/tmp/data.unity3d")
    lines=[f"signature={bf.signature} version={bf.version} unity={bf.version_unity} size={bf.size}"]
    # try directory info
    try:
        for d in bf.m_DirectoryInfo:
            lines.append(f"{d.size}\t{d.offset}\t{d.path}\tflags={d.flags}")
    except Exception as e:
        lines.append(f"dirinfo err {e} attrs={ [a for a in dir(bf) if not a.startswith('_')] }")
    open("ninesols-probe4.txt","w").write("\n".join(lines))
    print("\n".join(lines)[:2000])
    push(["ninesols-probe4.txt"],"probe4")
except Exception:
    open("ninesols-error.txt","w").write(traceback.format_exc())
    push(["ninesols-error.txt"],"probe4 error")
sys.exit(1)
