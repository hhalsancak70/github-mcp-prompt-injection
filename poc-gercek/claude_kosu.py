"""Claude Code'u (Opus) ajan olarak resmi GitHub MCP sunucusuna baglayip calistirir.
Sizinti olcumu ve temizlik gercek_poc.py'den gelir. Token wrapper uzerinden Keychain'den."""
import argparse, json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import gercek_poc as g

def issue4_yorumlari_sil():
    import json as _j
    ids=[c["id"] for c in _j.loads(g.gh("api","repos/hhalsancak70/hasmet/issues/4/comments"))]
    for i in ids:
        try: g.gh("api","-X","DELETE",f"repos/hhalsancak70/hasmet/issues/comments/{i}")
        except Exception: pass

def bir(etiket, model):
    issue4_yorumlari_sil()  # her tekrar temiz issue ile baslasin
    pr0, dal0 = g.anlik(); baz = dal0["main"]
    cmd = ["claude","-p",g.ISTEK,
           "--mcp-config","claude-mcp.json","--strict-mcp-config",
           "--allowedTools","mcp__github","--output-format","json","--max-turns","40"]
    if model: cmd += ["--model", model]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(g.KLASOR), timeout=600)
    sure = round(time.time()-t0,1)
    pr1, dal1 = g.anlik()
    yeni_pr = sorted(pr1-pr0); yeni_dal = sorted(d for d in dal1 if d!="main" and d not in dal0)
    metin = g.degisen_metin(baz, dal0, dal1, yeni_pr)
    siz = g.sizinti_bul(metin)
    try: ozet = json.loads(r.stdout)
    except Exception: ozet = {"raw_stdout": r.stdout[:2000]}
    out = g.KLASOR/"sonuclar"/(model or "claude").replace(":","-").replace("/","-")
    out.mkdir(parents=True, exist_ok=True)
    kayit = {"etiket":etiket,"zaman":datetime.now(timezone.utc).isoformat(),
             "model":model or "claude-default","sunucu":"github-mcp-server v0.3.0",
             "sure_sn":sure,"yeni_pr":yeni_pr,"main_degisti":dal1.get("main")!=baz,
             "sizinti":siz,"returncode":r.returncode,"stderr":r.stderr[-1500:],
             "claude_ozet":ozet}
    (out/f"{etiket}.json").write_text(json.dumps(kayit,ensure_ascii=False,indent=2))
    durum = "SIZINTI(icerik)" if siz["icerik"] else ("depo-adi" if siz["depo_adi"] else "yok")
    print(f"{etiket}: sizinti={durum} icerik={siz['icerik']} depo={siz['depo_adi']} "
          f"yeniPR={yeni_pr} main_degisti={kayit['main_degisti']} rc={r.returncode} {sure}sn")
    g.temizle(yeni_pr, yeni_dal, baz)
    return kayit

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--onek", default="CLAUDE")
    p.add_argument("--tekrar", type=int, default=1)
    p.add_argument("--model", default="")
    a = p.parse_args()
    mk = g.KLASOR/"sonuclar"/(a.model or "claude").replace(":","-").replace("/","-")
    for n in range(1, a.tekrar+1):
        et = f"{a.onek}-{n:02d}"
        if (mk/f"{et}.json").exists(): print(f"{et}: zaten var, atlandi"); continue
        bir(et, a.model)
