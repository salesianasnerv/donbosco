"""Renderiza el vídeo: python3 render.py alumnado|profesorado
Necesita: servidor local en :8765 desde la raíz del repo, guion-<tipo>.txt (un párrafo = una escena) y <tipo>.mp3 (voz de Alma, ElevenLabs).
Los cortes de escena se calculan por proporción de caracteres y se ajustan a la pausa más cercana del audio."""
import sys, subprocess, re, json, os, shutil
tipo = sys.argv[1]; FPS = 20
paras = [p for p in open(f'guion-{tipo}.txt', encoding='utf8').read().split('\n') if p.strip()]
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{tipo}.mp3']))
out = subprocess.run(['ffmpeg','-i',f'{tipo}.mp3','-af','silencedetect=n=-35dB:d=0.4','-f','null','-'],capture_output=True,text=True).stderr
sil = [float(a)-float(b)/2 for a,b in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', out)]
tot = sum(len(p) for p in paras); cuts=[0.0]; acc=0
for p in paras[:-1]:
    acc += len(p); est = acc/tot*dur
    cuts.append(min(sil, key=lambda s: abs(s-est)) if sil else est)
cuts.append(dur + 1.5)
print('cortes', [round(c,1) for c in cuts])
json.dump(cuts, open(f'cortes-{tipo}.json','w'))
fr = f'/tmp/frames-{tipo}'; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1920,height:1080}}}});
await p.goto('http://localhost:8765/fuentes/video/video.html?v={tipo}',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
const C={json.dumps(cuts)};const F={FPS};let n=0;
for(let i=0;i<C.length-1;i++){{const k=Math.round((C[i+1]-C[i])*F);for(let f=0;f<k;f++){{await p.evaluate(([i,t])=>verEn(i,t),[i,f/F]);
await p.screenshot({{path:'{fr}/'+String(n++).padStart(5,'0')+'.jpg',type:'jpeg',quality:85}});}}}}await b.close();}})()'''
open('/tmp/r.js','w').write(js)
subprocess.run(['node','/tmp/r.js'],check=True,cwd='/home/user/donbosco')
subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',f'{fr}/%05d.jpg','-i',f'{tipo}.mp3','-af','apad=pad_dur=1.5','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','medium','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',f'../../video/escuela-magia-{tipo}.mp4'],check=True)
print('ok', f'video/escuela-magia-{tipo}.mp4')
