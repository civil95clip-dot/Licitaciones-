import sys, zipfile, io, json, glob, os
import xml.etree.ElementTree as ET
NS={'a':'http://www.w3.org/2005/Atom'}
def ln(t): return t.rsplit('}',1)[-1]
def first(el, path):
    # path: list of local names, depth-first search
    cur=[el]
    for p in path:
        nxt=[]
        for c in cur:
            for ch in c.iter():
                if ch is not c and ln(ch.tag)==p: nxt.append(ch); break
        cur=nxt
        if not cur: return None
    return cur[0]
def txt(el,path):
    e=first(el,path); return e.text.strip() if e is not None and e.text else None
def children(el,name): return [c for c in el if ln(c.tag)==name]
def parse_entry(e):
    d={}
    for c in e:
        t=ln(c.tag)
        if t=='id': d['id']=c.text
        elif t=='link': d['link']=c.get('href')
        elif t=='title': d['title']=c.text
        elif t=='updated': d['updated']=c.text
        elif t=='summary': d['summary']=c.text
        elif t=='ContractFolderStatus': cfs=c
    else: pass
    if 'cfs' not in dir(): pass
    cfs=[c for c in e if ln(c.tag)=='ContractFolderStatus']
    if not cfs: return d
    cfs=cfs[0]
    d['expediente']=txt(cfs,['ContractFolderID'])
    d['estado']=txt(cfs,['ContractFolderStatusCode'])
    lcp=first(cfs,['LocatedContractingParty'])
    if lcp is not None:
        d['organo']=txt(lcp,['Party','PartyName','Name'])
        d['cp_organo']=txt(lcp,['Party','PostalAddress','PostalZone'])
        d['ciudad_organo']=txt(lcp,['Party','PostalAddress','CityName'])
        d['jerarquia']=[n.text for n in lcp.iter() if ln(n.tag)=='Name' and n.text][1:]
    pp=[c for c in cfs if ln(c.tag)=='ProcurementProject']
    if pp:
        pp=pp[0]
        d['tipo']=txt(pp,['TypeCode']); d['subtipo']=txt(pp,['SubTypeCode'])
        d['pbl_sin_iva']=txt(pp,['BudgetAmount','TaxExclusiveAmount'])
        d['pbl_con_iva']=txt(pp,['BudgetAmount','TotalAmount'])
        d['valor_estimado']=txt(pp,['BudgetAmount','EstimatedOverallContractAmount'])
        d['nuts']=txt(pp,['RealizedLocation','CountrySubentityCode'])
        d['lugar']=txt(pp,['RealizedLocation','CountrySubentity'])
        d['cpv']=txt(pp,['RequiredCommodityClassification','ItemClassificationCode'])
    tp=[c for c in cfs if ln(c.tag)=='TenderingProcess']
    if tp:
        d['fin_plazo']=txt(tp[0],['TenderSubmissionDeadlinePeriod','EndDate'])
        d['procedimiento']=txt(tp[0],['ProcedureCode'])
    res=[]
    for tr in [c for c in cfs if ln(c.tag)=='TenderResult']:
        res.append({'resultado':txt(tr,['ResultCode']),'fecha_adj':txt(tr,['AwardDate']),
          'adjudicatario':txt(tr,['WinningParty','PartyName','Name']),
          'importe_adj_sin_iva':txt(tr,['AwardedTenderedProject','LegalMonetaryTotal','TaxExclusiveAmount']),
          'ofertas':txt(tr,['ReceivedTenderQuantity'])})
    d['resultados']=res
    notices=[]
    for vn in [c for c in cfs if ln(c.tag)=='ValidNoticeInfo']:
        nt=txt(vn,['NoticeTypeCode'])
        for ap in vn.iter():
            if ln(ap.tag)=='AdditionalPublicationDocumentReference':
                notices.append((nt,txt(ap,['IssueDate']),txt(ap,['DocumentTypeCode']) if False else None))
        if not any(n[0]==nt for n in notices): notices.append((nt,None,None))
    d['anuncios']=[(n[0],n[1]) for n in notices]
    return d
def is_almeria(d):
    t=(d.get("title") or "").lower()
    if (d.get("nuts") or "") in ("","ES","ES6","ES61") and ("almer" in t or "(al)" in t or "(al-" in t): return True
    if (d.get('nuts') or '').startswith('ES611'): return True
    if (d.get('lugar') or '').lower().startswith('almer'): return True
    if (d.get('cp_organo') or '').startswith('04') and not d.get('nuts','') : return True
    if (d.get('cp_organo') or '').startswith('04') and (d.get('nuts') or '') in ('ES','ES6','ES61'): return True
    return False
def iter_streams(path):
    if path.endswith('.zip'):
        z=zipfile.ZipFile(path)
        for n in z.namelist():
            if n.endswith('.atom'): yield n, z.open(n)
    else: yield path, open(path,'rb')
out=sys.argv[1]; since=sys.argv[2]
best={}
if os.path.exists(out): best=json.load(open(out))
for p in sys.argv[3:]:
    try:
        for name,f in iter_streams(p):
            for ev,el in ET.iterparse(f,events=('end',)):
                if ln(el.tag)=='entry':
                    try: d=parse_entry(el)
                    except Exception as ex: d={}
                    el.clear()
                    if d.get('tipo')!='3' or (d.get('updated') or '')<since: continue
                    if not is_almeria(d): continue
                    k=d['id']; d['fuente']=os.path.basename(p)
                    if k not in best or best[k]['updated']<d['updated']: best[k]=d
    except Exception as ex: print('ERR',p,ex,file=sys.stderr)
json.dump(best,open(out,'w'),ensure_ascii=False)
print(len(best))
