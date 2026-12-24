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
    import UnityPy, resource
    print("rss MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
    env=UnityPy.load("/tmp/data.unity3d")
    print("loaded rss MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
    lines=[]
    for k,v in env.files.items():
        lines.append(f"{k}\t{type(v).__name__}\t{getattr(v,'file_size','?')}")
    open("ninesols-probe5.txt","w").write("\n".join(lines))
    print("\n".join(lines))
    push(["ninesols-probe5.txt"],"probe5")
except Exception:
    open("ninesols-error.txt","w").write(traceback.format_exc())
    push(["ninesols-error.txt"],"probe5 error")
sys.exit(1)
