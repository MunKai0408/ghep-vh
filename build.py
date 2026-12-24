import subprocess, sys, zipfile, os, glob, hashlib
subprocess.check_call([sys.executable,"-m","pip","install","-q","-U","gallery-dl"])
subprocess.check_call(["gallery-dl","-d","ns-src","https://gofile.io/d/yh47wVeC"])
ipas=glob.glob("ns-src/**/*.ipa",recursive=True)
print("ipas",ipas)
ipa=ipas[0]; size=os.path.getsize(ipa)
h=hashlib.md5()
with open(ipa,'rb') as f:
    for c in iter(lambda:f.read(8*1024*1024),b''): h.update(c)
z=zipfile.ZipFile(ipa)
lines=[f"file={ipa} size={size} md5={h.hexdigest()} entries={len(z.infolist())}"]
for i in z.infolist():
    lines.append(f"{i.file_size}\t{i.compress_size}\t{i.filename}")
open("ninesols-inventory.txt","w").write("\n".join(lines))
print(lines[0])
subprocess.check_call(["git","config","user.email","actions@github.com"])
subprocess.check_call(["git","config","user.name","actions"])
subprocess.check_call(["git","checkout","-B","ninesols-probe"])
subprocess.check_call(["git","add","-f","ninesols-inventory.txt"])
subprocess.check_call(["git","commit","-m","Nine Sols inventory probe"])
subprocess.check_call(["git","push","-f","origin","ninesols-probe"])
print("PROBE PUSHED")
sys.exit(1)
