import subprocess,sys,zipfile,os,glob,json,collections
subprocess.check_call([sys.executable,"-m","pip","install","-q","-U","gallery-dl","UnityPy"])
subprocess.check_call(["gallery-dl","-d","ns-src","https://gofile.io/d/yh47wVeC"])
ipa=glob.glob("ns-src/**/*.ipa",recursive=True)[0]
z=zipfile.ZipFile(ipa)
out=[]
for name in z.namelist():
    if name.endswith(("aa/catalog.json","aa/settings.json","Info.plist")) and "Mac/Contents/Info" not in name:
        out.append(f"== {name}\n"+z.read(name)[:4000].decode('utf-8','replace'))
# bundle objects
bundle=[n for n in z.namelist() if n.endswith("defaultlocalgroup_assets_all_2e9e7774e71897630757be6d67be217e.bundle")][0]
open("/tmp/b.bundle","wb").write(z.read(bundle))
import UnityPy
env=UnityPy.load("/tmp/b.bundle")
cnt=collections.Counter(); names=[]
for obj in env.objects:
    cnt[obj.type.name]+=1
    if obj.type.name in ("TextAsset","MonoBehaviour","Font","TMP_FontAsset"):
        try:
            d=obj.read(); names.append(f"{obj.type.name}\t{getattr(d,'m_Name','?')}\t{obj.path_id}")
        except Exception as e: names.append(f"{obj.type.name}\tERR {e}")
out.append("== bundle types "+str(dict(cnt)))
out.append("== bundle named\n"+"\n".join(names[:500]))
open("ninesols-probe2.txt","w").write("\n".join(out))
print("\n".join(out)[:3000])
subprocess.check_call(["git","config","user.email","actions@github.com"]);subprocess.check_call(["git","config","user.name","actions"])
subprocess.check_call(["git","checkout","-B","ninesols-probe"])
subprocess.check_call(["git","add","-f","ninesols-probe2.txt"]);subprocess.check_call(["git","commit","-m","probe2"])
subprocess.check_call(["git","push","-f","origin","ninesols-probe"])
sys.exit(1)
