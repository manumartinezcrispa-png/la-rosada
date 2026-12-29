"""Actualiza datos.enc.json (cifrado). La llave va en la variable LR_LLAVE, nunca en el repo.
  python3 herramienta/actualizar.py leer
  python3 herramienta/actualizar.py reserva '{"cod":"HM...","guest":"Nombre","in":"AAAA-MM-DD","out":"AAAA-MM-DD","n":6,"usd":100.5}'
  python3 herramienta/actualizar.py cobrada HM...      python3 herramienta/actualizar.py cancelada HM...
  python3 herramienta/actualizar.py revisado
"""
import base64,datetime,json,os,pathlib,re,secrets,sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
A=pathlib.Path(__file__).resolve().parent.parent/'datos.enc.json'
k=os.environ['LR_LLAVE'];K=AESGCM(base64.urlsafe_b64decode(k+'='*(-len(k)%4)))
V=json.loads(A.read_text());b=base64.b64decode(V['datos']);D=json.loads(K.decrypt(b[:12],b[12:],None))
def buscar(c):return next((r for r in D['reservas'] if r.get('cod')==c),None)
def guardar():
    iv=secrets.token_bytes(12);V['datos']=base64.b64encode(iv+K.encrypt(iv,json.dumps(D,ensure_ascii=False).encode(),None)).decode();A.write_text(json.dumps(V))
o,*p=sys.argv[1:]
if o=='leer':print(json.dumps({'reservas':sorted(D['reservas'],key=lambda r:r['in']),'config':{x:D['config'].get(x) for x in('airbnbAt','datosAt')}},ensure_ascii=False,indent=1));sys.exit()
if o=='reserva':
    r=json.loads(p[0]);i,f=(datetime.date.fromisoformat(r[x]) for x in('in','out'))
    assert re.fullmatch(r'HM[A-Z0-9]{8}',r['cod']) and r['guest'].strip() and 0<(f-i).days<90 and 0<float(r['usd'])<20000,'datos inválidos'
    v=buscar(r['cod']);n={x:r.get(x) for x in('cod','guest','in','out','n','usd')}
    if v:v.update({x:y for x,y in n.items() if y is not None});print('actualizada')
    else:
        D['reservas'].append({**n,'id':'ab-'+r['cod'],'src':'Airbnb','cobrada':False});print('agregada')
    c=[q['guest'] for q in D['reservas'] if q.get('cod')!=r['cod'] and q['in']<r['out'] and q['out']>r['in']]
    if c:print('OJO, se pisa con:',c)
elif o=='cobrada':buscar(p[0])['cobrada']=True;print('cobrada')
elif o=='cancelada':
    v=buscar(p[0])
    if v:D['reservas'].remove(v)
    print('quitada' if v else 'no estaba')
elif o=='revisado':
    h=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)));D['config'].update(airbnbAt=f'{h.day}/{h.month} a las {h:%H:%M}',datosAt=f'{h.day}/{h.month}/{h.year}');print(D['config']['airbnbAt'])
else:sys.exit(__doc__)
guardar()
