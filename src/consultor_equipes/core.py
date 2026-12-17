"""Strain diagnosis core: load, meetings, focus, blockers -> suggestions."""
import json
DEMO=[
 {"name":"Ana","team":"Platform","loadPct":118,"meetingsH":14,"focusH":6,"blockers":3,"queue":9},
 {"name":"Bruno","team":"Platform","loadPct":96,"meetingsH":10,"focusH":12,"blockers":1,"queue":5},
 {"name":"Carla","team":"Product","loadPct":132,"meetingsH":16,"focusH":4,"blockers":4,"queue":12},
 {"name":"Diego","team":"Product","loadPct":74,"meetingsH":6,"focusH":20,"blockers":0,"queue":3},
 {"name":"Elisa","team":"Support","loadPct":88,"meetingsH":8,"focusH":14,"blockers":2,"queue":6},
 {"name":"Fabio","team":"Support","loadPct":64,"meetingsH":5,"focusH":22,"blockers":0,"queue":2},
 {"name":"Gabi","team":"Data","loadPct":104,"meetingsH":12,"focusH":8,"blockers":2,"queue":8},
 {"name":"Heitor","team":"Data","loadPct":52,"meetingsH":4,"focusH":24,"blockers":1,"queue":1},
]
def _num(p,k,lo,hi):
    v=p.get(k)
    if not isinstance(v,(int,float)) or isinstance(v,bool) or not lo<=v<=hi:
        raise ValueError(f"{p.get('name','?')}: {k} must be {lo}..{hi}")
    return float(v)
def diagnose(people):
    if not isinstance(people,list) or not people: raise ValueError("people must be a non-empty array")
    items=[]; suggestions=[]
    for p in people:
        if not isinstance(p,dict) or not str(p.get("name","")).strip(): raise ValueError("each person needs a name")
        load=_num(p,"loadPct",0,300); meet=_num(p,"meetingsH",0,60); focus=_num(p,"focusH",0,60)
        block=_num(p,"blockers",0,50); queue=_num(p,"queue",0,200)
        strain=round(min(100,max(0,(load-50)*0.55+meet*1.1-focus*0.5+block*4+queue*0.8)),1)
        reasons=[]
        if load>100: reasons.append(f"load {load:g}% over capacity")
        if meet>=12: reasons.append(f"{meet:g}h of meetings")
        if focus<8: reasons.append(f"only {focus:g}h focus")
        if block>=2: reasons.append(f"{block:g} blockers")
        if queue>=8: reasons.append(f"queue of {queue:g}")
        status="attention" if strain>=50 else "ok"
        items.append({"name":p["name"],"team":p.get("team",""),"score":strain,"status":status,
          "detail":(f"{p.get('team','')} · "+("; ".join(reasons) if reasons else "balanced load, healthy focus")).strip(" ·")})
        if strain>=50:
            if load>100: suggestions.append(f"Rebalance {p['name']}: move work until load is under 90%.")
            if meet>=12: suggestions.append(f"Cut or async-ify 3h of {p['name']}'s meetings this week.")
            if block>=2: suggestions.append(f"Unblock {p['name']} first: {block:g} blockers stall the queue.")
            if queue>=8: suggestions.append(f"Stop starting, start finishing: cap {p['name']}'s queue at 5.")
    items.sort(key=lambda x:-x["score"])
    bottlenecks=[i["name"] for i in items if i["score"]>=50]
    avg=round(sum(i["score"] for i in items)/len(items),1)
    if not suggestions: suggestions=["No bottleneck: protect focus time and review again next week."]
    return {"items":items,"stats":[str(len(items)),str(avg),str(len(bottlenecks)),str(len(suggestions))],
      "summary":{"people":len(items),"avgStrain":avg,"bottlenecks":bottlenecks,"suggestions":suggestions}}
def demo(): return diagnose([dict(p) for p in DEMO])
def grafico_svg(result=None):
    r=result or demo(); bars=""
    for i,it in enumerate(r["items"]):
        y=70+i*44; w=round(it["score"]*5.2,1)
        bars+=f'<text x="30" y="{y+18}" fill="#f4f1ea" font-size="16">{it["name"]}</text><rect x="170" y="{y}" width="{w}" height="24" rx="8" fill="#fb7185"/><text x="{180+w}" y="{y+18}" fill="#fb7185" font-size="16">{it["score"]}</text>\n'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 {90+len(r["items"])*44}"><rect width="100%" height="100%" fill="#1f0d12"/><text x="30" y="40" fill="#fb7185" font-size="24" font-weight="bold">ARA 1266 · Strain by person</text>\n{bars}</svg>\n'
def parse_input(text):
    data=json.loads(text)
    people=data.get("people") if isinstance(data,dict) else data
    return diagnose(people)
