"""Calcula cuándo empieza cada escena: casa los signos de puntuación del guion con las pausas reales de la voz."""
import re, subprocess, sys
def cortes(tipo):
    paras = [p for p in open(f'guion-{tipo}.txt', encoding='utf8').read().split('\n') if p.strip()]
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{tipo}.mp3']))
    log = subprocess.run(['ffmpeg','-i',f'{tipo}.mp3','-af','silencedetect=n=-35dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    P = [(float(a)-float(b)/2, float(b)) for a,b in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', log) if float(a) < dur-.2]
    # trozos entre signos; fin = True si el trozo cierra párrafo
    T = []
    for p in paras:
        tr = [x for x in re.findall(r'[^.!?…:,]+[.!?…:,]*', p) if re.search(r'\w', x)]
        T += [(len(re.sub(r'\W','',x))+1, x.rstrip()[-1] in '.!?…', i == len(tr)-1) for i,x in enumerate(tr)]
    rit = (dur - sum(b for _,b in P)) / sum(n for n,_,_ in T)
    # estados: (última pausa usada) ; cada signo se casa con una pausa o se salta
    Q = [(0.0,0.0)] + P; est = {(0,0): (0.0, [])}
    acc = [0]
    for n,_,_ in T: acc.append(acc[-1]+n)
    m = len(T)
    def voz(i,j): return Q[j][0]-Q[i][0]-sum(Q[k][1] for k in range(i+1,j))-Q[i][1]/2-Q[j][1]/2
    for a in range(m-1):
        for i in range(len(Q)):
            if (a,i) not in est: continue
            c0,cam = est[(a,i)]
            for b in range(a+1, min(m, a+9)):
                salto = sum(3 if T[k-1][2] else (.8 if T[k-1][1] else .2) for k in range(a+1,b))
                esp = (acc[b]-acc[a])*rit
                for j in range(i+1, min(len(Q), i+9)):
                    d = voz(i,j)
                    if d > esp*2+1.5: break
                    c = c0 + salto + ((d-esp)/(.25+.18*esp))**2 + sum(Q[k][1]*1.5 for k in range(i+1,j)) + (max(0,.35-Q[j][1])*4 if T[b-1][2] else 0)
                    if (b,j) not in est or c < est[(b,j)][0]: est[(b,j)] = (c, cam+[(b,j)])
    mejor = None
    for (a,i),(c,cam) in est.items():
        if a < m-8 or a == 0: continue
        esp=(acc[m]-acc[a])*rit; d=dur-Q[i][0]-Q[i][1]/2-sum(q for _,q in Q[i+1:])
        c += ((d-esp)/(.25+.18*esp))**2 + sum(3 if T[k-1][2] else .5 for k in range(a+1,m))
        if mejor is None or c < mejor[0]: mejor=(c,cam)
    M = dict(mejor[1]); fin = [k+1 for k,t in enumerate(T) if t[2]][:-1]
    assert all(f in M for f in fin), 'algún final de párrafo no tiene pausa'
    # anclas (letras leídas, segundo en que vuelve la voz) para situar cualquier palabra
    global ANCLAS; ANCLAS = [(0, 0.0)] + [(acc[a], Q[j][0]+Q[j][1]/2) for a,j in mejor[1]] + [(acc[m], dur)]
    return [0.0]+[Q[M[f]][0] for f in fin]+[dur], [Q[M[f]][1] for f in fin], mejor[0]
def momentos(tipo, cuts):
    """Segundo (desde el inicio de su escena) en que se dice cada texto data-cue de video.html."""
    import bisect
    cortes(tipo); L = lambda t: sum(len(re.sub(r'\W','',x))+1 for x in re.findall(r'[^.!?…:,]+[.!?…:,]*', t) if re.search(r'\w', x))
    paras = [p for p in open(f'guion-{tipo}.txt', encoding='utf8').read().split('\n') if p.strip()]
    claves = set(re.findall(r"'((?:El|Y|Infantil|si|ponen|Durante|Martes|Los|La|y) [^'<>$]*)'\]", open('video.html', encoding='utf8').read())) | {'Durante la semana'}
    out = {}; base = 0
    for i, p in enumerate(paras):
        for c in claves:
            k = p.lower().find(c.lower())
            if k < 0: continue
            n = base + L(p[:k]); j = bisect.bisect_right([a for a,_ in ANCLAS], n) - 1
            (a0,t0),(a1,t1) = ANCLAS[j], ANCLAS[min(j+1, len(ANCLAS)-1)]
            t = t0 + (n-a0)/max(1,a1-a0)*(t1-t0) - cuts[i]
            out.setdefault(i, {})[c] = round(max(.2, t), 2)
        base += L(p)
    return out
if __name__ == '__main__': print(cortes(sys.argv[1]))
