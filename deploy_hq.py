import json,pathlib,subprocess,base64,hashlib,sys
root=pathlib.Path('workspace/roofn-site')
imgs=sorted((root/'img-hq').glob('*.webp'))
def call(files,target=None):
 body={"name":"roofn","files":files,"projectSettings":{"framework":None}}
 if target: body["target"]=target
 args={"requestBody":body}
 payload=json.dumps(args)
 print('payload kb',len(payload)//1024,'files',len(files),flush=True)
 r=subprocess.run(['vercel','call-tool','--name','create_deployment','--arguments-json',payload],capture_output=True,text=True,timeout=180)
 print(r.stdout[:900]);print(r.stderr[:400],flush=True)
 return r
# Upload/register image blobs in chunks via preview deployments.
refs=[]
chunk=[];size=0
for p in imgs:
 data=base64.b64encode(p.read_bytes()).decode()
 entry={"file":f"img/{p.name}","data":data,"encoding":"base64"}
 if chunk and size+len(data)>90000:
  call(chunk) if '--final-only' not in sys.argv else None;chunk=[];size=0
 chunk.append(entry);size+=len(data)
 refs.append({"file":f"img/{p.name}","sha":hashlib.sha1(p.read_bytes()).hexdigest(),"size":p.stat().st_size})
if chunk and '--final-only' not in sys.argv:call(chunk)
# Final production: index inline + sha references to registered images.
index={"file":"index.html","data":(root/'index.html').read_text(),"encoding":"utf-8"}
call([index]+refs,target="production")
