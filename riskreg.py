#!/usr/bin/env python3
"""riskreg - Risk Register CLI"""

import csv,json,re,sys
from pathlib import Path

P={"确定":5,"高":4,"中":3,"低":2}
I={"高":5,"中":3,"低":1}

def _sev(s):
  return "严重" if s>=20 else("高" if s>=12 else("中" if s>=6 else"低"))
def _cc(t): return t.replace("**","").strip()
def _sr(l):
  p=l.strip().split("|")
  if p and p[0].strip()=="":p=p[1:]
  if p and p[-1].strip()=="":p=p[:-1]
  return[x.strip() for x in p]
def _is_s(l):
  return"---"in l and bool(re.match(r"^\s*\|[\s|-]+\|\|?\s*$",l))
def _is_r(l):
  s=l.strip();return s.startswith("|")and s.endswith("|")and"---"not in s

def parse_t(ls,st):
  rs=[];i=st
  while i<len(ls)and _is_r(ls[i]):
    c=_sr(ls[i])
    if len(c)>=5:
      prob=_cc(c[3]);imp=_cc(c[4])
      ps=P.get(prob,0);isc=I.get(imp,0)
      r={"id":c[0].strip(),"d":c[1].strip()if len(c)>1 else"",
         "cat":c[2].strip()if len(c)>2 else"",
         "prob":prob if prob in P else"?",
         "imp":imp if imp in I else"?",
         "status":_cc(c[5])if len(c)>5 else"",
         "mit":c[6].strip()if len(c)>6 else"",
         "score":ps*isc}
      r["sev"]=_sev(r["score"]);rs.append(r)
    i+=1
  return rs,i

def find_t(fp):
  with open(fp,encoding="utf-8")as f:
    ls=f.read().split(chr(10))
  ts=[];i=0
  while i<len(ls):
    if _is_r(ls[i])and i+1<len(ls)and _is_s(ls[i+1]):
      hd=""
      for j in range(i-1,max(i-5,-1),-1):
        if ls[j].strip().startswith("##"):
          hd=ls[j].strip().lstrip("#").strip();break
      rs,ni=parse_t(ls,i+2)
      if rs:ts.append({"h":hd,"rs":rs});i=ni;continue
    i+=1
  return ts

def rep_t(rs,ttl):
  sr=sorted(rs,key=lambda r:-r["score"])
  if not sr:print("(empty)");return
  print("="*58);print("  "+ttl);print("="*58)
  print(f"{"ID":<6} {"Cat":<8} {"Scr":>4} {"Sev":<6} {"Status":<10} Desc")
  print("-"*58)
  for r in sr:
    d=r["d"][:45]
    print(f"{r["id"]:<6} {r["cat"]:<8} {r["score"]:>4}  {r["sev"]:<6} {r["status"]:<10} {d}")
  print("="*58)
  print(f"Total:{len(sr)}risks,sum:{sum(r["score"]for r in sr)}")
def rep_j(rs):print(json.dumps(rs,ensure_ascii=False,indent=2))
def rep_c(rs):
  fn=["id","d","cat","prob","imp","score","sev","status","mit"]
  w=csv.DictWriter(sys.stdout,fieldnames=fn);w.writeheader();w.writerows(rs)
def val(rs):
  iss=[];seen=set()
  for r in rs:
    if r["id"]in seen:iss.append("Dup "+r["id"])
    seen.add(r["id"])
    if r["prob"]=="?":iss.append(r["id"]+" prob")
    if r["imp"]=="?":iss.append(r["id"]+" impact")
    if not r["mit"]:iss.append(r["id"]+" mit")
  if not iss:print("OK"+str(len(rs))+"risks")
  else:
    for x in iss:print("  "+x)

def main():
  a=sys.argv[1:]
  if not a or a[0]in("-h","--help"):print(__doc__);return
  fp=a[0]
  if not Path(fp).exists():print("Not found:",fp);sys.exit(1)
  fl=set(a[1:])
  ts=find_t(fp)
  if not ts:print("No tables");sys.exit(1)
  rs=ts[0]["rs"]
  if"--val"in fl:val(rs);return
  if"--trend"in fl:
    for i in range(1,len(ts)):
      p={r["id"]:r for r in ts[i-1]["rs"]}
      c={r["id"]:r for r in ts[i]["rs"]}
      print(ts[i-1]["h"]+"->"+ts[i]["h"])
      for rid in sorted(set(list(p)+list(c))):
        if rid not in p:print("  +"+rid)
        elif rid not in c:print("  -"+rid)
        elif p[rid]["status"]!=c[rid]["status"]:
          print("  ~"+rid+":"+p[rid]["status"]+"->"+c[rid]["status"])
    return
  if"--json"in fl:rep_j(rs)
  elif"--csv"in fl:rep_c(rs)
  else:rep_t(rs,Path(fp).name)

if __name__=="__main__":main()
