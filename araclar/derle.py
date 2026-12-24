#!/usr/bin/env python3
"""yz-* Claude eklentilerini sabitlenmiş kaynaklardan derler.
Kullanım: python3 araclar/derle.py CIKTI_KLASORU [ONBELLEK_KLASORU]
Kaynaklar kaynaklar.json'daki commit'e, blog dosyaları sha256'ya sabittir."""
import hashlib, io, json, re, shutil, subprocess, sys, urllib.request, zipfile
from pathlib import Path
import yaml

KOK = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve()
CACHE = Path(sys.argv[2] if len(sys.argv) > 2 else OUT / ".onbellek").resolve()
C = json.loads((KOK / "kaynaklar.json").read_text())
COP = shutil.ignore_patterns(".git", "node_modules", "__pycache__", "tests", "test_*", "*.test.*", "evals", ".DS_Store")

def repo(ad):
    d = CACHE / ad.replace("/", "__"); sha = C["repolar"][ad]
    if not d.exists():
        d.mkdir(parents=True)
        g = lambda *a: subprocess.run(["git", "-C", str(d), *a], check=True)
        g("init", "-q"); g("fetch", "-q", "--depth", "1", f"https://github.com/{ad}", sha); g("checkout", "-q", sha)
    got = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert got == sha, f"{ad}: beklenen {sha}, bulunan {got}"
    return d

def blog(ad):
    f = CACHE / "blog" / ad; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists(): f.write_bytes(urllib.request.urlopen(f"https://dorukyalcinsoy.com/{ad}", timeout=60).read())
    b = f.read_bytes(); assert hashlib.sha256(b).hexdigest() == C["blog"][ad], f"{ad}: içerik değişmiş"
    return b

def fm(t):
    m = re.match(r"---\n(.*?)\n---\n?", t, re.S)
    if not m: return {}, t
    try: meta = yaml.safe_load(m[1]) or {}
    except yaml.YAMLError:  # tırnaksız ':' içeren tek satırlık alanlar
        meta = dict(s.split(": ", 1) for s in m[1].splitlines() if re.match(r"[\w-]+: ", s))
    return meta, t[m.end():]

def yaz(d, meta, govde):
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text("---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=10**6) + "---\n" + govde)

def uygula(d, ad, s):
    meta, g = fm((d / "SKILL.md").read_text())
    meta = {k: v for k, v in meta.items() if k in ("description", "allowed-tools", "argument-hint", "license")}
    meta = {"name": ad, **meta}
    if s.get("aciklama"): meta["description"] = s["aciklama"]
    if s.get("elle"): meta["disable-model-invocation"] = True
    for a, b in s.get("degistir", {}).items():
        assert a in g, f"{ad}: '{a}' bulunamadı"; g = g.replace(a, b)
    yaz(d, meta, g)

def yama(d, ad, s):  # güvenlik: dışarı veri gönderen adımları değiştirir
    for dosya, y in s.get("yama", {}).items():
        f = d / dosya
        if isinstance(y, str): assert f.exists(); f.write_text(y); continue
        t = f.read_text(); assert t.count(y[0]) == 1, f"{ad}/{dosya}: yama uymuyor"; f.write_text(t.replace(*y))

shutil.rmtree(OUT / "yz", ignore_errors=True)
for p, P in C["eklentiler"].items():
    R = OUT / "yz" / p; notlar = []
    (R / ".claude-plugin").mkdir(parents=True)
    (R / ".claude-plugin/plugin.json").write_text(json.dumps({"name": p, "version": C["surum"], "description": P["aciklama"], "author": {"name": "yeozyurt"}}, ensure_ascii=False, indent=2))
    for ad, s in P["skiller"].items():
        d = R / "skills" / ad
        if "ozel" in s: shutil.copytree(KOK / "ozel" / ad, d)
        elif "zip" in s:
            z = zipfile.ZipFile(io.BytesIO(blog(s["zip"])))
            for n in z.namelist():
                q = Path(n)
                if n.endswith("/") or "__MACOSX" in n or q.name.startswith(("test_", ".")): continue
                assert ".." not in q.parts and not q.is_absolute()
                h = d.joinpath(*q.parts[1:]); h.parent.mkdir(parents=True, exist_ok=True); h.write_bytes(z.read(n))
        elif "md" in s:
            d.mkdir(parents=True); (d / "SKILL.md").write_bytes(blog(s["md"]))
        elif "komut" in s:
            m = re.search(rf"commands/{ad}\.md`\n+```markdown\n(.*?)\n```", blog(s["komut"]).decode(), re.S)
            d.mkdir(parents=True); (d / "SKILL.md").write_text(m[1] + "\n")
        elif "yonlendirici" in s:   # birçok skill'i tek açıklama altında toplar
            satir = []
            for kaynak, yollar in s["yonlendirici"].items():
                for y in yollar:
                    src = repo(kaynak) / y; h = d / "rehber" / src.name
                    shutil.copytree(src, h, ignore=COP); meta, g = fm((h / "SKILL.md").read_text()); (h / "SKILL.md").unlink()
                    (h / "REHBER.md").write_text(g)
                    for md in h.rglob("*.md"): md.write_text(md.read_text().replace("SKILL.md", "REHBER.md"))
                    satir.append(f"| `{src.name}` | {' '.join(str(meta['description']).split())[:230].replace('|','/')} |")
            yaz(d, {"name": ad, "description": s["aciklama"]}, f"\n# {s['baslik']}\n\nİşe uyan satırı seç, **yalnızca** `rehber/<ad>/REHBER.md` dosyasını oku ve uygula. Hepsini birden okuma.\nRehberlerde adı geçen diğer skill'ler bu klasörde aynı adla durur; yoksa o adımı atla.\n\n| Rehber | Ne zaman |\n|---|---|\n" + "\n".join(satir) + "\n")
            yama(d, ad, s)
            notlar += [(ad, k) for k in s["yonlendirici"]]; continue
        else:
            src = repo(s["repo"]) / s["yol"]
            if s.get("yalniz"):
                d.mkdir(parents=True)
                for y in s["yalniz"]:
                    (shutil.copytree if (src / y).is_dir() else shutil.copy2)(src / y, d / y)
            else: shutil.copytree(src, d, ignore=COP)
            for g in s.get("sil", []):
                for x in list(d.glob(g)): shutil.rmtree(x) if x.is_dir() else x.unlink()
            notlar.append((ad, s["repo"]))
        yama(d, ad, s); uygula(d, ad, s)
    lis = R / "LICENSES"; lis.mkdir(); n = ["# Üçüncü taraf kaynaklar\n"]
    for ad, k in notlar:
        n.append(f"- {ad}: https://github.com/{k} @ {C['repolar'][k]} (değiştirildi: hook'lar çıkarıldı, açıklama kısaltıldı)")
        for f in list(repo(k).glob("LICEN*")) + list(repo(k).glob("NOTICE*")): shutil.copy2(f, lis / f"{k.replace('/', '__')}__{f.name}")
    (R / "NOTICE.md").write_text("\n".join(n) + "\n")
    F = [f for f in R.rglob("*") if f.is_file()]
    print(f"{p}: {len(P['skiller'])} skill, {len(F)} dosya, {sum(f.stat().st_size for f in F)/1e6:.1f} MB")
