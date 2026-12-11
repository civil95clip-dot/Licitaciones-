# Genera data.json para la app a partir del estado acumulado (all.json)
import json, sys, re, datetime
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
today = datetime.date.today()
since = (today - datetime.timedelta(days=61)).isoformat()
EXCL = re.compile(r'alquiler de maquinaria|acuerdo marco para la contrataci|sistema din[aá]mico|obras habituales|bolsa de horas|suministro de elementos', re.I)
def short(o, junta):
    o = (o or '').strip()
    for a, b in [('Junta de Gobierno Local del Ayuntamiento de ', 'Ayto. '), ('Junta De Gobierno Local del Ayuntamiento de ', 'Ayto. '),
                 ('Junta de Gobierno del Ayuntamiento de ', 'Ayto. '), ('JUNTA DE GOBIERNO LOCAL AYUNTAMIENTO DE ', 'Ayto. '),
                 ('Alcaldía del Ayuntamiento de ', 'Ayto. '), ('Pleno del Ayuntamiento de ', 'Ayto. '),
                 ('Junta de Gobierno de la Diputación Provincial de Almería', 'Diputación de Almería'),
                 ('Presidencia de la Autoridad Portuaria de', 'Autoridad Portuaria de'),
                 ('Empresa de Transformación Agraria S.A.,S.M.E., M.P., (TRAGSA)', 'TRAGSA'), ('Empresa de Transformación Agraria S.A.,S.M.E., M.P.', 'TRAGSA'),
                 ('Agencia de Vivienda y Rehabilitación de Andalucía (AVRA)', 'AVRA'), ('Servicio Andaluz de Salud', 'SAS'),
                 ('Agencia Pública Andaluza de Educación', 'APAE'), ('Consejería Delegada de Gestión de Aguas del Levante Almeriense', 'Galasa')]:
        if o.startswith(a): o = b + o[len(a):]
    if o.startswith('Ayto. '): o = 'Ayto. ' + o[6:].title().replace(' De ', ' de ').replace(' Del ', ' del ').replace(' La ', ' la ') if o[6:].isupper() else o
    return o
def grupo(o, junta):
    if junta: return 'Junta de Andalucía'
    if 'Diputaci' in o: return 'Diputación de Almería'
    if any(w in o for w in ['Ayuntamiento', 'Ayto.', 'Municipal', 'Consorcio', 'Mancomunidad', 'Urbanismo', 'Galasa']): return 'Ayuntamientos y entes locales'
    return 'Estado y otros'
rows = []
for v in d.values():
    e = v.get('estado'); t = ' '.join((v.get('title') or '').split())
    if EXCL.search(t): continue
    an = v.get('anuncios', [])
    pub = sorted([a[1] for a in an if a[0] in ('DOC_CN', 'DOC_PIN', 'DOC_CD') and a[1]])
    adjn = sorted([a[1] for a in an if a[0] in ('DOC_CAN_ADJ', 'DOC_FORM') and a[1]])
    res = v.get('resultados') or []
    fadj = max([x['fecha_adj'] for x in res if x.get('fecha_adj')] or [None] ) or (adjn[-1] if adjn else None)
    if e in ('PUB', 'PRE'): fp = v.get('fin_plazo') or '9'; cat = 'abierto' if fp >= today.isoformat() else 'cerrado'
    elif e == 'EV': cat = 'evaluacion'
    elif e in ('ADJ', 'RES'):
        if (fadj or v['updated'][:10]) < since: continue
        cat = 'adjudicada'
    else: continue
    junta = (v.get('fuente') or '').startswith('Plataformas') or (v.get('link') or '').startswith('https://www.juntadeandalucia')
    o = short(v.get('organo'), junta)
    imp = sum(float(x['importe_adj_sin_iva']) for x in res if x.get('importe_adj_sin_iva')) or None
    rows.append(dict(id=v['id'].rsplit('/', 1)[-1], cat=cat, estado=e, organo=o, grupo=grupo(o, junta), objeto=t, exp=v.get('expediente'),
        pbl=float(v['pbl_sin_iva']) if v.get('pbl_sin_iva') else None, pub=pub[0] if pub else None, plazo=v.get('fin_plazo'),
        adj=fadj, adjudicatario='; '.join(sorted({x['adjudicatario'] for x in res if x.get('adjudicatario')})) or None,
        importe=imp, lotes=len(res), ofertas=';'.join(x.get('ofertas') or '' for x in res) or None,
        url=v.get('link') if (v.get('link') or '').startswith('https://') else None, act=v['updated'][:16]))
rows.sort(key=lambda r: r['id'])
fuente = max((v['updated'] for v in d.values()), default='')[:16]
try: prev = json.load(open(out))
except Exception: prev = None
if prev and prev.get('rows') == rows and prev['meta'].get('desde') == since:
    print('UNCHANGED', prev['meta']); sys.exit(0)
meta = dict(generado=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), fuente=fuente, desde=since, n=len(rows))
json.dump(dict(meta=meta, rows=rows), open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print('CHANGED', meta)
