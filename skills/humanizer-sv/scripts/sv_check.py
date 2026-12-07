#!/usr/bin/env python3
"""Deterministisk kontroll av svenska AI-markörer. Ingen AI-detektor: den visar
det som går att räkna (ord, ordföljd, rytm, typografi, konkretion) så att omskrivningen
kan riktas. Användning: python3 sv_check.py fil.txt [--json] [--source original.txt[,uppgifter.txt]]
--source listar siffror och egennamn i texten som inte finns i källorna (möjliga påhitt)."""
import json, re, sys
from statistics import mean

# Ord och fraser som AI-svenska överanvänder. Nivå 1 räcker ensamma; nivå 2 räknas först vid upprepning.
TIER1 = [
    r"i dagens (snabbrörliga|digitala|moderna|föränderliga)", r"i en (alltmer|allt mer) (digital|globaliserad|uppkopplad)",
    r"spelar en (avgörande|viktig|central|nyckel)roll", r"spelar en (avgörande|viktig|central) roll", r"en allt viktigare roll",
    r"sammanfattningsvis", r"avslutningsvis", r"det är (viktigt|värt) att (notera|understryka|komma ihåg|påpeka)",
    r"för det första", r"för det andra", r"för det tredje", r"när det kommer till", r"i slutändan", r"låt oss",
    r"djupdyk", r"mångfacetterad", r"banbrytande", r"sömlös", r"navigera (i|genom)", r"en resa (mot|genom)",
    r"(dra|dra full) nytta av (teknikens|dess) potential", r"fullt ut", r"inte bara .{1,60}? utan (även|också)",
    r"möjliggör", r"bidra till att", r"säkerställa att", r"på ett (ansvarsfullt|hållbart|effektivt) (och \w+ )?sätt",
    r"hitta (en|rätt) balans", r"driven(,| och)", r"lagspelare", r"många bollar i luften", r"lösningsorienterad",
    r"passion för", r"ser fram emot möjligheten", r"värdefull kompetens", r"dynamisk miljö",
    r"det handlar (i grunden|ytterst|i slutändan) om", r"är (inte|aldrig) (problemet|frågan)", r"det är dags att",
    r"kan man konstatera", r"en genomtänkt strategi", r"enorma möjligheter", r"betydande utmaningar",
]
TIER2 = ["avgörande", "dessutom", "därutöver", "vidare", "samtidigt", "tydligt", "centrala?", "innovativa?", "hållbar(t|a)?",
         "effektiv(t|a|isera)?", "potential", "utmaning(ar|en)?", "möjlighet(er|erna)?", "transparens", "främja", "aspekt(er)?",
         "faktorer", "avseende", "gällande", "bland annat", "olika", "viktig(t|a)?"]
SUBJ = {"jag", "vi", "du", "ni", "han", "hon", "den", "det", "de", "dom", "man", "detta", "denna", "dessa", "min", "mitt",
        "mina", "vår", "vårt", "våra", "många", "flera", "alla", "ingen", "inget", "några"}
FRONTED = {"i", "på", "när", "efter", "sedan", "under", "om", "för", "med", "till", "enligt", "trots", "eftersom", "innan",
           "medan", "därför", "då", "där", "här", "nu", "ändå", "redan", "också", "förra", "nästa", "varje", "hos", "från",
           "vid", "inom", "utan", "mot", "bland", "genom", "att", "varför", "hur", "vad", "vem", "vilken", "vilket", "först",
           "sist", "sen", "igår", "idag", "halvvägs", "uppför", "nedför", "ovanför", "inne", "ute", "hemma", "kanske", "ofta",
           "aldrig", "alltid", "sällan", "ibland", "mest", "helst", "så", "dessutom", "samtidigt", "däremot", "sedan"}
FINITE = {"är", "var", "har", "hade", "kan", "kunde", "ska", "skulle", "blir", "blev", "får", "fick", "går", "gick",
          "kommer", "kom", "finns", "fanns", "måste", "vill", "ville", "bör", "borde", "gör", "gjorde", "ger", "gav", "tar",
          "tog", "står", "stod", "ligger", "låg", "säger", "sa", "sade", "visar", "innebär", "handlar", "krävs", "gäller"}
GLOSS = [r"vilket (tyder på|visar|innebär|gör att|ger|betyder|understryker|speglar)", r"något som (tyder|visar|understryker|speglar)",
         r"det (visar|tyder på|understryker|speglar) (att|hur)", r"en (stabil|god|solid|bra) grund att bygga vidare på",
         r"bakom (den|de) (siffran|siffrorna) finns", r"(\w+ )?bevisar (inget|ingenting)[^.]*, men", r"\balltså\b",
         r"det säger (en hel del|mycket) om", r"vilket är (ett tecken|en signal) på"]
# Nya mönster ur Wikipedias Signs of AI writing (december 2026), översatta och testade på svenska
DISCLAIM = [r"\bsnarare än\b", r"bör (ses|förstås|läsas) som", r"ska inte förväxlas med", r"bör skiljas från",
            r"\b(det|detta|siffran|resultatet) (visar|innebär|betyder) inte att"]
COPULA = [r"\b(fungerar|tjänar|agerar) som\b", r"\butgör\b", r"\berbjuder\b", r"\bbjuder på\b", r"\bkännetecknas av\b",
          r"kan stoltsera med"]
VAGUE = [r"\b(experter|kritiker|forskare|bedömare|observatörer) (menar|anser|hävdar|påpekar|varnar)",
         r"\bflera (studier|undersökningar|källor|rapporter)\b", r"\bforskning(en)? (visar|tyder på)", r"\bmånga (menar|anser)\b",
         r"\b(förknippad|förknippat|förknippade|kopplad|kopplat|kopplade) (med|till)\b"]
# Packad meningsbyggnad: inskott, svansar och tredelade uppräkningar. Svag signal (mänsklig svenska 0–2,2
# per 100 ord, AI 0,6–3,3), därför bara en notering med exempel. Se SKILL.md steg 3, "Bygg enkelt".
PACKED = {"inskott": r",\s+(ett|en)\s+[\wåäö-]+(\s+[\wåäö-]+){0,3}\s+(med|som|där|för)\b",
          "som … och som": r"\bsom\b[^.!?]{1,60}\boch som\b",
          "vilket/något som-svans": r",\s+(vilket|något som)\b",
          "även om-svans": r",\s+(även om|trots att|samtidigt som)\b",
          "uppräkning A, B och C": r"\b[\wåäö-]+(\s[\wåäö-]+)?,\s[\wåäö-]+(\s[\wåäö-]+){0,2}\s(och|samt|eller)\s[\wåäö-]+"}
CONNECTOR_OPEN = {"dessutom", "samtidigt", "vidare", "därutöver", "slutligen", "avslutningsvis", "sammanfattningsvis",
                  "därför", "således", "följaktligen"}

def sentences(par):
    par = re.sub(r"\s+", " ", par.strip())
    parts = re.split(r"(?<=[.!?])\s+(?=[–—\-\"”A-ZÅÄÖ0-9])", par)
    return [p for p in parts if len(p.split()) >= 1]

def words(s): return re.findall(r"[\wåäöÅÄÖéÉ\-]+", s)

def check(text):
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    body = [p for p in paras if len(words(p)) >= 8]  # hoppa över hälsningsfraser och namnrader
    sents = [s for p in body for s in sentences(p)]
    low = text.lower()
    issues = []
    t1 = {}
    for pat in TIER1:
        n = len(re.findall(pat, low))
        if n: t1[pat] = n
    t2 = {}
    for w in TIER2:
        n = len(re.findall(r"\b" + w + r"\b", low))
        if n >= 2: t2[w] = n
    # Ordföljd: hur många meningar börjar med subjekt resp. framflyttat led
    starts = []
    for s in sents:
        w = [x.lower() for x in words(s)]
        if not w: continue
        if s.lstrip().startswith(("–", "—", "-")): continue  # repliker
        first = w[0]
        if first not in SUBJ and first not in FRONTED and len(w) > 1 and (w[1] in FINITE or re.fullmatch(r"\w{2,}(ar|er|ir|or|de|te|dde|tte|ade)", w[1])):
            first = "<subst>"  # substantiv som subjekt följt av finit verb: Romanen skildrar, Glas reflekterar
        starts.append(first)
    n_s = len(starts) or 1
    subj_first = sum(1 for w in starts if w in SUBJ or w == "<subst>") / n_s
    fronted = sum(1 for w in starts if w in FRONTED) / n_s
    conn_open = [w for w in starts if w in CONNECTOR_OPEN]
    det_start = sum(1 for s in sents if re.match(r"\s*Det (är|finns|handlar|krävs|gäller)\b", s)) / n_s
    # Rytm: tre eller fler meningar i rad inom ±4 ord
    runs = []
    for p in body:
        L = [len(words(s)) for s in sentences(p)]
        i = 0
        while i < len(L) - 2:
            j = i
            while j + 1 < len(L) and max(L[i:j + 2]) - min(L[i:j + 2]) <= 4: j += 1
            if j - i >= 2: runs.append((L[i:j + 1], sentences(p)[i][:60])); i = j + 1
            else: i += 1
    lens = [len(words(s)) for s in sents]
    def is_frag(s_):  # kort och utan finit verb: "Vissa mer än andra." men inte "Torsken var perfekt stekt."
        w = [x.lower() for x in words(s_)]
        return len(w) <= 4 and not any(x in FINITE or x != "inte" and re.fullmatch(r"\w{2,}(ar|er|ir|or|de|te|dde|tte|ade|ts|ds)", x) for x in w)
    short_frag = sum(1 for s_ in sents if is_frag(s_))
    long_chain = sum(1 for s in sents if len(words(s)) >= 40 and s.count(",") >= 4)
    gloss = {pat: n for pat in GLOSS if (n := len(re.findall(pat, low)))}
    disclaim = {pat: n for pat in DISCLAIM if (n := len(re.findall(pat, low)))}
    copula = {pat: n for pat in COPULA if (n := len(re.findall(pat, low)))}
    vague = {pat: n for pat in VAGUE if (n := len(re.findall(pat, low)))}
    # Komman: komma före konjunktion är en engelsk vana (mänsklig svenska 1,2 per 1 000 ord, AI 4, våra
    # tidiga omskrivningar 13,6). Totalt: mänsklig svenska 2,8 komman per 100 ord.
    nw = max(1, len(words(text)))
    comma_conj = len(re.findall(r",\s+(och|men|för|så|eller)\s", low))
    comma_rate = round(100 * text.count(",") / nw, 1)
    band = round(sum(1 for x in [len(words(s)) for s in sents] if 8 <= x <= 20) / max(1, len(sents)), 2)
    other_punct = len(re.findall(r"\(|:\s| – |;", text))
    packed = {}
    for k, pat in PACKED.items():
        hits = [m.group(0) for m in re.finditer(pat, text)]
        if hits: packed[k] = hits[:3]
    packed_rate = round(100 * sum(len(re.findall(p_, text)) for p_ in PACKED.values()) / nw, 1)
    # Negativ kontrast
    negc = len(re.findall(r"\binte\b[^.!?]{0,80}\b(utan|däremot)\b", low)) + len(re.findall(r"är inte [^.!?]{1,40}\. (problemet|det|frågan)", low))
    # Typografi
    typo = {}
    if "—" in text: typo["långt tankstreck — (svenska använder – med mellanslag)"] = text.count("—")
    if re.search(r"\s-\s", text): typo["bindestreck som tankstreck (svenska: – )"] = len(re.findall(r"\s-\s", text))
    if re.search(r"[“„]", text): typo["engelska citattecken “ ” (svenska: ” ”)"] = len(re.findall(r"[“„]", text))
    if re.search(r"\d%", text): typo["procent utan mellanslag (svenska: 25 %)"] = len(re.findall(r"\d%", text))
    if re.search(r"\b\d{1,3},\d{3}\b", text): typo["tusentalskomma (svenska: 1 000)"] = 1
    if re.search(r"\b[A-ZÅÄÖ]{2,}s\b", text): typo["genitiv utan kolon (EU:s, AI:s)"] = len(re.findall(r"\b[A-ZÅÄÖ]{2,}s\b", text))
    heads = [l for l in text.splitlines() if l.strip() and len(l.split()) <= 8 and not l.strip().endswith((".", "!", "?", ","))]
    tc = [h for h in heads if ":" not in h and not re.search(r"\d", h) and len([w for w in h.split() if w[:1].isalpha()]) >= 3
          and all(w[:1].isupper() for w in h.split() if w[:1].isalpha())]
    if tc: typo["Versaler I Rubriker (engelsk stil)"] = len(tc)
    colons = len(re.findall(r":\s+[a-zåäö]", text))
    qs = sum(1 for s in sents if s.endswith("?"))
    paren = text.count("(")
    plens = [len(words(p)) for p in body]
    # Konkretion: siffror, egennamn mitt i meningen, månader/veckodagar, enheter. Mäter inte sanning, bara täthet.
    conc = 0
    for s_ in sents:
        toks = s_.split()
        conc += sum(1 for t in toks[1:] if re.match(r"[A-ZÅÄÖ][a-zåäöé]+", t) and t.rstrip(".,;:)!?") not in ("AI", "Jag", "Det"))
        conc += sum(1 for t in toks[1:] if re.match(r"[A-ZÅÄÖ]{2,}", t))
    conc += len(re.findall(r"\b\d+([,.]\d+)?\b", text))
    conc += len(re.findall(r"\b(januari|februari|mars|april|maj|juni|juli|augusti|september|oktober|november|december|måndag|tisdag|onsdag|torsdag|fredag|lördag|söndag)\w*", low))
    conc_rate = round(100 * conc / max(1, len(words(text))), 1)
    res = {
        "ord": len(words(text)), "meningar": len(sents), "stycken": len(body),
        "nivå1_fraser": t1, "nivå2_upprepade": t2,
        "andel_subjekt_först": round(subj_first, 2), "andel_framflyttat_led": round(fronted, 2),
        "andel_Det_är/finns-start": round(det_start, 2), "sambandsord_först_i_mening": conn_open,
        "negativ_kontrast": negc, "tolkande_glosor": gloss, "likformiga_meningsserier": runs,
        "meningslängd_medel": round(mean(lens), 1) if lens else 0,
        "meningslängd_min_max": [min(lens), max(lens)] if lens else [],
        "korta_fragment(<=4 ord)": short_frag, "kommakedjor(>=40 ord)": long_chain,
        "styckelängder": plens, "kolon_inledning": colons, "frågor": qs, "parenteser": paren,
        "typografi": typo, "konkretion_per_100_ord": conc_rate,
        "rättande_förbehåll": disclaim, "kopula_undvikande": copula, "vaga_källor_och_samband": vague,
        "komma_före_konjunktion": comma_conj, "komman_per_100_ord": comma_rate,
        "andel_meningar_8_20_ord": band, "parentes_kolon_tankstreck": other_punct,
        "packad_meningsbyggnad_per_100_ord": packed_rate, "packad_meningsbyggnad": packed,
    }
    # Bedömning (trösklar kalibrerade på testkorpusen, se references/testresultat.md)
    if t1: issues.append(f"{sum(t1.values())} nivå 1-fraser: skriv om dem")
    if t2: issues.append("upprepade nivå 2-ord: " + ", ".join(f"{k}×{v}" for k, v in t2.items()))
    if conn_open: issues.append("meningar som börjar med sambandsord: " + ", ".join(conn_open))
    if gloss: issues.append(f"{sum(gloss.values())} tolkande glosor (vilket tyder på…, alltså, en god grund att bygga vidare på): låt fakta stå utan förklaring")
    if disclaim: issues.append(f"{sum(disclaim.values())} rättande förbehåll (snarare än, bör ses som, visar inte att): säg det positiva påståendet")
    if copula: issues.append("kopula-undvikande: " + ", ".join(re.sub(r"\\b|[()?]", "", k) for k in copula) + ": skriv är/har")
    if vague: issues.append(f"{sum(vague.values())} vaga källor eller samband (experter menar, flera studier, kopplad till): ange källan eller sambandet, annars stryk")
    if comma_conj >= 2 and comma_conj > 0.3 * nw / 100: issues.append(f"{comma_conj} komman före och/men/för/så/eller: stryk kommat eller dela meningen")

    if band > 0.85 and len(sents) >= 8: issues.append(f"{band:.0%} av meningarna är 8–20 ord (AI ≈ 76 %, människor ≈ 60 %): gör några kortare eller längre")
    if negc: issues.append(f"{negc} negativa kontraster (inte X utan Y / X är inte problemet)")
    if runs: issues.append(f"{len(runs)} serier med 3+ lika långa meningar: slå ihop eller dela")
    if short_frag >= 3: issues.append(f"{short_frag} korta fragment: humaniseringsstil som detektorer känner igen")
    if long_chain: issues.append(f"{long_chain} kommakedjor: dela upp")
    if typo: issues.append("typografi: " + "; ".join(typo))
    if len(plens) >= 4:
        m = mean(plens); cv = (sum((x - m) ** 2 for x in plens) / len(plens)) ** 0.5 / m
        if cv < 0.15: issues.append(f"alla stycken är nästan lika långa ({plens}): låt minst ett vara tydligt kortare eller längre")
    notes = []
    if subj_first > 0.5 and conc_rate < 10: notes.append(f"{subj_first:.0%} av meningarna börjar med subjektet: flytta fram tid, plats, objekt eller bisats där det låter naturligt (sänker Undetectable, inte Grammarly)")
    if packed_rate >= 1.5: notes.append(f"packad meningsbyggnad {packed_rate} per 100 ord (AI-text ofta 1,5–3): dela upp i enkla huvudsatser, t.ex. " + "; ".join(f"{k}: ”{v[0]}”" for k, v in packed.items()))
    if conc_rate < 5: issues.append(f"konkretion {conc_rate} per 100 ord (under 5 = hög risk): för lite namn, siffror, platser och datum. Starka detektorer flaggar generiskt innehåll oavsett stil. Använd detaljer ur källan eller be användaren om riktiga detaljer. Hitta aldrig på")
    elif conc_rate < 7: notes.append(f"konkretion {conc_rate}: medelrisk, höj mot 7 bara med sanna detaljer")
    if notes: res["notering"] = "; ".join(notes)
    if comma_rate > 5 and nw >= 80:
        res["notering"] = (res.get("notering", "") + "; " if res.get("notering") else "") + \
            f"{comma_rate} komman per 100 ord (mänsklig svenska i snitt 2,8, men upp till 6): dela långa meningar om det går"
    res["åtgärder"] = issues
    return res

def new_specifics(text, source):
    """Siffror och egennamn i texten som inte finns i källan (original plus användarens uppgifter)."""
    src = source.lower()
    nums = {n for n in re.findall(r"\d[\d ,.]*\d|\d", text) if n.replace(" ", "") not in src.replace(" ", "")}
    names = set()
    for line in text.splitlines():
      for s_ in sentences(line):
        for t in s_.split()[1:]:
            t = t.strip(".,;:()!?”\"–")
            if re.match(r"[A-ZÅÄÖ][\wåäö\-]+$", t) and t.lower()[:5] not in src and t.lower() not in FRONTED | SUBJ:
                names.add(t)
    return sorted(nums), sorted(names)

if __name__ == "__main__":
    srcfile = None
    if "--source" in sys.argv:
        i = sys.argv.index("--source"); srcfile = sys.argv[i + 1]; del sys.argv[i:i + 2]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in args:
        r = check(open(f, encoding="utf-8").read())
        if "--json" in sys.argv: print(json.dumps({"fil": f, **r}, ensure_ascii=False)); continue
        print(f"== {f}: {r['ord']} ord, {r['meningar']} meningar, subjekt först {r['andel_subjekt_först']:.0%}, framflyttat {r['andel_framflyttat_led']:.0%}, konkretion {r['konkretion_per_100_ord']}, stycken {r['styckelängder']}")
        for i in r["åtgärder"] or ["inga räknebara markörer kvar"]: print("  -", i)
        if r.get("notering"): print("  *", r["notering"])
        if srcfile:
            src = "\n".join(open(x, encoding="utf-8").read() for x in srcfile.split(","))
            nums, names = new_specifics(open(f, encoding="utf-8").read(), src)
            if nums or names:
                print("  ! finns inte i källorna (behåll bara det du säkert vet är sant):", ", ".join(nums + names))
