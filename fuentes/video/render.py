"""Renderiza el vídeo: python3 render.py alumnado|profesorado
Necesita: servidor local en :8765 desde la raíz del repo, guion-<tipo>.txt (un párrafo = una escena) y <tipo>.mp3 (voz de Alma, ElevenLabs eleven_v4; guion-<tipo>.voz.txt lleva las indicaciones de tono).
La música de fondo se sintetiza con musica.py y baja sola cuando suena la voz.
Los cortes de escena salen de cortes.py."""
import sys, subprocess, json, os, shutil
from cortes import cortes, momentos
tipo = sys.argv[1]; FPS = 20
cuts = cortes(tipo)[0]; dur = cuts[-1]; cuts[-1] = dur + 2.5
print('cortes', [round(c,1) for c in cuts])
json.dump(cuts, open(f'cortes-{tipo}.json','w'))
cues = momentos(tipo, cuts); json.dump(cues, open(f'cues-{tipo}.json','w'), ensure_ascii=False, indent=1)
fr = f'/tmp/frames-{tipo}'; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
cola = []
for i in range(len(cuts)-1):
    cola += [(i, f/FPS) for f in range(round((cuts[i+1]-cuts[i])*FPS))]
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const Q={json.dumps(cola)},P={min(4, os.cpu_count())};
await Promise.all([...Array(P).keys()].map(async w=>{{const p=await b.newPage({{viewport:{{width:1920,height:1080}}}});
await p.goto('http://localhost:8765/fuentes/video/video.html?v={tipo}',{{waitUntil:'networkidle'}});await p.evaluate(C=>document.fonts.ready.then(()=>{{ponCues(C);limpiar()}}),{json.dumps(cues)});
for(let n=w;n<Q.length;n+=P){{await p.evaluate(q=>verEn(...q),Q[n]);await p.screenshot({{path:'{fr}/'+String(n).padStart(5,'0')+'.jpg',type:'jpeg',quality:85}});}}}}));await b.close();}})()'''
open('/tmp/r-'+tipo+'.js','w').write(js)
subprocess.run(['node','/tmp/r-'+tipo+'.js'],check=True,cwd='/home/user/donbosco')
mus = f'/tmp/musica-{tipo}.wav'; subprocess.run([sys.executable,'musica.py',str(dur+2.5),mus],check=True)
mezcla = ('[1:a]aformat=sample_rates=44100:channel_layouts=mono,loudnorm=I=-16:TP=-2,aresample=44100,apad=pad_dur=2.5,asplit[v][k];'
          '[2:a]volume=0.30[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=500[md];[v][md]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]')
subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',f'{fr}/%05d.jpg','-i',f'{tipo}.mp3','-i',mus,'-filter_complex',mezcla,'-map','0:v','-map','[a]','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','medium','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',f'../../video/escuela-magia-{tipo}.mp4'],check=True)
print('ok', f'video/escuela-magia-{tipo}.mp4')
