import traceback
try:
    import subprocess,sys,zipfile,os,glob,collections
    subprocess.check_call([sys.executable,"-m","pip","install","-q","-U","gallery-dl","UnityPy"])
    subprocess.check_call(["gallery-dl","-d","ns-src","https://gofile.io/d/yh47wVeC"])
    ipa=glob.glob("ns-src/**/*.ipa",recursive=True)[0]
    z=zipfile.ZipFile(ipa)
    name=[n for n in z.namelist() if n.endswith("Data/data.unity3d")][0]
    with z.open(name) as f, open("/tmp/data.unity3d","wb") as o:
        import shutil; shutil.copyfileobj(f,o,8*1024*1024)
    print("extracted",os.path.getsize("/tmp/data.unity3d"))
    import UnityPy
    env=UnityPy.load("/tmp/data.unity3d")
    cnt=collections.Counter(); tas=[]
    for obj in env.objects:
        cnt[obj.type.name]+=1
        if obj.type.name=="TextAsset":
            try:
                d=obj.read(); script=d.m_Script
                if isinstance(script,str): script=script.encode('utf-8','surrogateescape')
                tas.append((d.m_Name,len(script),obj.path_id,script))
            except Exception as e: tas.append((f"ERR {e}",0,obj.path_id,b""))
    print(dict(cnt)); print("textassets",len(tas))
    with open("ninesols-probe3.txt","w") as f:
        f.write(str(dict(cnt))+"\n")
        for n,s,p,_ in sorted(tas,key=lambda x:-x[1]): f.write(f"{s}\t{n}\t{p}\n")
    with zipfile.ZipFile("ninesols-textassets.zip","w",zipfile.ZIP_DEFLATED) as zo:
        for n,s,p,script in tas:
            safe="".join(c if c.isalnum() or c in "._-" else "_" for c in n)
            zo.writestr(f"{safe}__{p}.bin",script)
    print("zip",os.path.getsize("ninesols-textassets.zip"))
    subprocess.check_call(["git","config","user.email","actions@github.com"]);subprocess.check_call(["git","config","user.name","actions"])
    subprocess.check_call(["git","checkout","-B","ninesols-probe"])
    subprocess.check_call(["git","add","-f","ninesols-probe3.txt","ninesols-textassets.zip"])
    subprocess.check_call(["git","commit","-m","probe3 textassets"])
    subprocess.check_call(["git","push","-f","origin","ninesols-probe"])
    sys.exit(1)

except SystemExit:
    raise
except Exception:
    open('ninesols-error.txt','w').write(traceback.format_exc())
    import subprocess
    subprocess.run(['git','config','user.email','actions@github.com']);subprocess.run(['git','config','user.name','actions'])
    subprocess.run(['git','checkout','-B','ninesols-probe'])
    subprocess.run(['git','add','-f','ninesols-error.txt']);subprocess.run(['git','commit','-m','probe3 error'])
    subprocess.run(['git','push','-f','origin','ninesols-probe'])
    raise
