const el=id=>document.getElementById(id),view=el('view'),ctx=view.getContext('2d'),btn=el('run'),msg=el('status')
let model,photo,boxes,version=0
async function openPhoto(src,name){
 const token=++version
 btn.disabled=true;boxes=null;el('results').hidden=true;photo=null;ctx.clearRect(0,0,view.width,view.height)
 try{
 const im=new Image();im.src=src;await im.decode()
 if(token!==version)return
 const scale=Math.min(1,1400/Math.max(im.width,im.height))
 view.width=Math.max(1,Math.round(im.width*scale));view.height=Math.max(1,Math.round(im.height*scale))
 photo=im;el('caption').textContent=name;draw();msg.textContent='Ready to inspect.';btn.disabled=false
 }catch{if(token===version)msg.textContent='Choose a valid JPG, PNG or WebP photo.'}
 finally{if(src.startsWith('blob:'))URL.revokeObjectURL(src)}
}
function sample(){openPhoto('India_000043.jpg','Sample 043 · RDD2022 India')}
el('sample').onclick=sample
el('file').onchange=e=>{const f=e.target.files[0];if(f)openPhoto(URL.createObjectURL(f),f.name);e.target.value=''}
function overlap(a,b){
 const i=Math.max(0,Math.min(a.r,b.r)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.b,b.b)-Math.max(a.y,b.y))
 return i/((a.r-a.x)*(a.b-a.y)+(b.r-b.x)*(b.b-b.y)-i)
}
function draw(){
 if(!photo)return
 const w=view.width,h=view.height
 ctx.drawImage(photo,0,0,w,h)
 if(!boxes)return
 const keep=[],mask=new Uint8Array(w*h),font=Math.max(14,Math.round(w/40))
 ctx.font='bold '+font+'px sans-serif';ctx.lineWidth=Math.max(2,w/280)
 for(const a of boxes){
 if(a.score<=el('level').value/100)break
 if(keep.some(b=>a.k===b.k&&overlap(a,b)>.45))continue
 const x=Math.max(0,Math.round(a.x)),y=Math.max(0,Math.round(a.y)),r=Math.min(w,Math.round(a.r)),b=Math.min(h,Math.round(a.b))
 if(x>=r||y>=b)continue
 keep.push(a)
 for(let j=y;j<b;j++)mask.fill(1,j*w+x,j*w+r)
 ctx.strokeStyle=ctx.fillStyle=a.k?'#ff704e':'#ffdc45';ctx.strokeRect(x,y,r-x,b-y)
 const text=(a.k?'Pothole ':'Crack ')+Math.round(a.score*100)+'%',tw=ctx.measureText(text).width+10,tx=Math.max(0,Math.min(x,w-tw)),ty=Math.max(font+6,y)
 ctx.fillRect(tx,ty-font-6,tw,font+6);ctx.fillStyle='#102925';ctx.fillText(text,tx+5,ty-4)
 }
 const n=keep.filter(a=>a.k).length
 el('holes').textContent=n;el('cracks').textContent=keep.length-n
 el('coverage').textContent=(100*mask.reduce((a,b)=>a+b,0)/mask.length).toFixed(2)+'% of the photo covered by boxes'
 el('results').hidden=false;msg.textContent=keep.length?'Inspection complete.':'No detections at this threshold. Check manually.'
}
el('level').oninput=e=>{el('pct').textContent=e.target.value+'%';draw()}
btn.onclick=async()=>{
 const token=version;btn.disabled=true;msg.textContent='Running YOLO11n… First run downloads the model.'
 try{
 ort.env.wasm.numThreads=1
 model??=await ort.InferenceSession.create('verified.onnx',{executionProviders:['wasm']})
 if(token!==version)return
 const c=document.createElement('canvas');c.width=c.height=640
 const g=c.getContext('2d'),s=640/Math.max(view.width,view.height),w=Math.round(view.width*s),h=Math.round(view.height*s),dx=(640-w)>>1,dy=(640-h)>>1
 g.fillStyle='#727272';g.fillRect(0,0,640,640);g.drawImage(photo,dx,dy,w,h)
 const px=g.getImageData(0,0,640,640).data,N=640*640,t=new Float32Array(3*N)
 for(let i=0;i<N;i++)for(let k=0;k<3;k++)t[k*N+i]=px[4*i+k]/255
 const out=await model.run({[model.inputNames[0]]:new ort.Tensor('float32',t,[1,3,640,640])})
 if(token!==version)return
 const d=out[model.outputNames[0]].data,n=8400;boxes=[]
 for(let i=0;i<n;i++){
 const crack=d[4*n+i],hole=d[5*n+i],score=Math.max(crack,hole)
 if(score<=.1)continue
 const x=(d[i]-dx)/s,y=(d[n+i]-dy)/s,u=d[2*n+i]/(2*s),v=d[3*n+i]/(2*s)
 boxes.push({x:x-u,y:y-v,r:x+u,b:y+v,k:hole>crack,score})
 }
 boxes.sort((a,b)=>b.score-a.score);draw()
 }catch(e){if(token===version)msg.textContent='Could not run the model. '+e.message.slice(0,170)}
 finally{if(token===version)btn.disabled=false}
}
el('save').onclick=()=>{const a=document.createElement('a');a.download='RoadGuard.png';a.href=view.toDataURL();a.click()}
sample()
