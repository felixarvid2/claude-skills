---
name: humanizer-sv
description: Skriv om svensk text så att den låter skriven av en människa och får låga poäng i AI-detektorer (ZeroGPT, Smodin, Grammarly, Undetectable, Copyleaks, Pangram, GPTZero). Tar bort svenska AI-markörer (ord, mallar, ordföljd, rytm, typografi), bygger upp konkretion med riktiga detaljer och mäter resultatet med ett kontrollskript och valfritt mot detektorerna. Använd när någon vill "avAI:a", humanisera, få bort AI-tonen eller sänka AI-poängen på en svensk text, eller när du själv skriver svensk text som inte ska låta som AI. Svenska regler, inte översatta engelska.
---

# Humanizer för svenska

Målet är svensk text som en svensk läsare och en AI-detektor båda läser som mänsklig. Reglerna nedan är
**uppmätta**: varje påstående om vad som sänker en poäng kommer från tester mot riktiga detektorer på svenska
texter (se `references/testresultat.md`). Engelska humanizer-regler fungerar bara delvis på svenska.

## Det viktigaste först (uppmätt)

1. **Stilputs räcker mot de svaga detektorerna, inte mot de starka.** Om man tar bort AI-fraser, mallen och
   typografin går ZeroGPT och Smodin till 0. Undetectable (flerspråkig XLM-klassificerare, samma klass som
   Copyleaks och Pangram) låg kvar på 60–80 % så länge innehållet var generiskt. Grammarly bytte modell i
   december 2026 och flaggar AI:s meningsbyggnad oavsett ordval (se punkt 3).
2. **Konkretion är den största spaken mot starka detektorer.** Samma debattartikel gick från 65 till 17 % när
   allmänna påståenden ersattes med namn, siffror, platser och datum. Nyhetstext med tät konkretion fick 10 %.
   Mänskliga svenska texter från före 2020 får 2–18 % i samma detektor.
3. **Enkel meningsbyggnad slår Grammarly.** En sak per huvudsats, satserna ihopbundna med `och`, inga inskott
   (`…, ett IT-bolag med ett åttiotal anställda`), inga svansar (`…, ett arbete som jag fick leda och som tog…`,
   `…, även om…`) och inga uppräkningar med tre led. Ett personligt brev gick från 100 till 0 i Grammarly och
   14 % i Undetectable, en LinkedIn-text 73 → 0 och en produkttext 100 → 0. Samma stycke med AI:ns
   meningsbyggnad och enkla ord gav 100; med enkel meningsbyggnad och AI:ns ord gav det 0. Det är
   strukturen, inte orden.
4. **Svensk ordföljd (V2) sänker Undetectable.** Exakt samma innehåll gick från 63 till 20 % när meningarna fick
   börja med tid, plats, objekt eller bisats i stället för subjektet (`Sju minuter tog samtalet`,
   `På Sahlgrenska läser…`). Grammarly bryr sig inte om det: enkla meningar med subjektet först klarade
   båda detektorerna när innehållet var konkret.
5. **Stryk tolkande glosor.** AI förklarar varje fakta (`vilket tyder på att…`, `har förvaltningen alltså en
   stabil grund att bygga vidare på`, `Bakom den siffran finns…`). Det var den största skillnaden mellan en
   rapport på 68 % och samma rapport på 12 % (och 0 i de andra tre detektorerna).
6. **Sätt inte komma före `och`, `men`, `för`, `så`, `eller`.** Mänsklig svenska har 1,2 sådana komman per
   1 000 ord, AI-original 4,0 och våra egna tidiga omskrivningar 13,6. Att stryka dem tog Grammarly från
   75–100 till 0 på tre av tio texter och sänkte Undetectable med 1–22 procentenheter. Håll också nere det
   totala antalet komman (mänsklig svenska har i snitt 2,8 per 100 ord).
7. **Det som "låter mänskligt" enligt engelska humanizers fungerar inte.** Slang och slarv (59 %), korta
   hackiga fragment, scenöppningar ("Klockan var tjugo i tolv…") och generiska jag-anekdoter (53–65 %)
   flaggades. Långa kommakedjor gav 99 %.
8. **Ett eget utkast från användaren slår allt.** När en människas text bara putsades (stavning, kommatering,
   tydligare meningar men samma ordning och ordval) fick den 0 i Grammarly i fem fall av fem. Skrevs samma
   innehåll om med AI:ns egna ord blev det 42–100.
9. **Hitta aldrig på fakta.** Konkretionen måste vara sann: ur källtexten, ur användarens egna uppgifter
   eller ur källor du har kontrollerat. Saknas detaljer: fråga (steg 1).

## Arbetsgång

### 0. Läs av uppdraget
**Har användaren ett eget utkast, även ett slarvigt: putsa det i stället för att skriva om det.** Behåll
ordningen, ordvalen och meningsbyggnaden. Rätta stavning och kommatering, gör otydliga meningar tydliga och
stryk upprepningar. Har användaren bara stödord: skriv ut dem med användarens egna ord och i deras ordning
(två av tre sådana texter fick 0 i Grammarly). Resten av arbetsgången gäller text som AI har skrivit.

Ta reda på genre (skoluppsats, debattartikel, personligt brev, nyhet, blogg, rapport, mejl, inlägg), mottagare
och vem som "skriver". Finns ett eget textprov från användaren: matcha dess meningslängd, ordval och
skiljetecken. Behåll registret (en formell rapport ska inte bli talspråk). Kör kontrollen på originalet:

```bash
python3 scripts/sv_check.py original.txt
```
Ska texten mätas mot detektorerna (steg 7): mät originalet också, så att du vet om omskrivningen gör det
bättre. AI-original kan redan få 0 i Grammarly, och en lätt omskrivning höjde en sådan text till 38.

### 1. Samla konkretion (gör detta innan du skriver om)
Lista allt konkret som redan finns i texten: namn, platser, siffror, datum, institutioner, titlar, citat,
egna erfarenheter. Räkna `konkretion_per_100_ord` i kontrollen. Under 5 betyder att starka detektorer kommer
att flagga texten hur väl den än är skriven.

Om texten är generisk, **fråga användaren** efter 3–6 riktiga detaljer som passar genren, till exempel:
- personligt brev: arbetsgivare, ort, årtal, verktyg, ett konkret resultat, något från annonsen
- skoluppsats/debatt: källan eller undersökningen med namn och år, en plats, ett exempel ur egen vardag
- blogg: datum, platser, priser, namn på ställen, vad som gick snett
- rapport: tabellvärden, metod, urval, årtal

Fråga en gång. Har användaren redan sagt att det inte finns några detaljer, fråga inte igen. Kan eller vill
användaren inte svara: skriv om ändå med det som finns och med fakta du säkert vet (en roman, en
rapport från IPCC, ett riksdagsbeslut), om inte användaren har sagt att inga nya fakta får läggas till. Lista sedan i ditt svar, inte i den färdiga texten, var detaljer
skulle göra mest nytta (`ett eget exempel i stycke 2`, `källa med år i stycke 3`). Säg rakt ut att starka
detektorer troligen ger högt utslag utan dem. I testet låg en klimatuppsats byggd på allmänkunskap kvar på
73 %. Med två egna detaljer från eleven sjönk den till 47 %.

### 2. Bryt mallen (struktur)
AI-svenska följer samma disposition oavsett ämne: tes ("X har blivit en allt viktigare del av…") →
fördelar → risker → "Sammanfattningsvis… både möjligheter och utmaningar" → uppmaning. **Bryt den även när
det inte finns några detaljer att lägga till.** Två skoltexter utan detaljer behöll fyra stycken (inledning,
för, emot, slutsats) och fastnade på 28 och 70 i Grammarly. Samma innehåll i två eller tre stycken med
ståndpunkten först, motargumentet inbakat i resonemanget och utan balanserande slutstycke fick 0, och
Undetectable sjönk från 45–52 till 23–33 %. Gör så här:
- Börja i materialet: en siffra, ett beslut, en iakttagelse. Inte i en allmän bakgrund.
- Stryk meningar som inte bär information ("Det är viktigt att komma ihåg att varje situation är unik").
  Att stryka höjer konkretionen utan att något hittas på.
- Ingen balanserad för/emot-symmetri om inte genren kräver den. Låt en sida väga tyngre, men ta inte
  ställning åt användaren: utgå från originalets slutsats (`en del av en bredare energimix` blir `Sverige
  ska bygga ny kärnkraft och samtidigt fortsätta med vind och sol`).
- **Inga tolkande glosor.** Efter en siffra eller ett faktum: lägg inte till vad det "visar", "tyder på",
  "innebär" eller "säger om". Stryk `alltså`, `vilket ger`, `något som understryker`, `vilket bidrar till`,
  `och speglar`, `en god grund att bygga vidare på`, `Ett enstaka X bevisar inget, men…`. Står tolkningen
  för något nytt, skriv den som ett eget påstående med eget innehåll.
- **Inga rättande förbehåll** (nytt hos modeller från mitten av 2026): `bör ses som X snarare än Y`,
  `det visar inte att…`, `ska inte förväxlas med`, `bör skiljas från`. Fyra sådana i en rapport höjde
  Undetectable från 12 till 18 %.
- **Inga vaga källor eller samband.** `Experter menar`, `kritiker hävdar`, `flera studier visar`, `forskning
  visar` utan namn och år: ange källan, stryk påståendet eller skriv det som skribentens egen åsikt. `förknippad med`, `kopplad till`: säg vad sambandet är
  (`var vd för`, `undervisade i`).
- Inget sammanfattande slutstycke. Sluta på en konkret punkt, ett krav med adressat och datum, eller en
  sista iakttagelse.
- Stycken av olika längd. I sakprosa hellre färre och längre stycken (60–90 ord) än många på 30 ord: samma
  rapport fick 79 i Grammarly i sex korta stycken och 0 i tre långa.

### 3. Meningar (byggnad, ordföljd och rytm)
- **Bygg enkelt.** Skriv en sak per huvudsats och bind ihop dem med `och`, `men` eller punkt. Packa inte in
  information i inskott, appositioner och relativsvansar. Det betyder inte korta meningar: att hacka upp en
  text i många korta meningar höjde Grammarly (ett mejl 27 → 63, en rapport 45 → 100). Lös bara upp de
  packade konstruktionerna och låt resten stå:
  - `Sedan hösten 2021 är jag projektassistent på Kodkraft i Örebro, ett IT-bolag med ett åttiotal anställda.`
    → `Jag har jobbat på Kodkraft i Örebro sedan hösten 2021 och är projektassistent där. Företaget har
    ungefär åttio anställda.`
  - `…flyttade vi projektplaneringen till Jira, ett arbete som jag fick leda och som tog längre tid än…` →
    `…flyttade vi projektplaneringen till Jira. Jag ledde det och det tog mycket längre tid än någon trodde.`
  - `Det är lugnare där, bättre vatten och mindre ryssar, även om de hittar dit också.` → `Det är lugnare där
    och vattnet är bättre. Ryssarna har visserligen hittat dit också, men de är färre.`
  Det är den viktigaste regeln mot Grammarly (se punkt 3 ovan). Den får texten att låta rakare, inte
  slarvigare: inga stavfel, inget talspråk. Inskott och uppräkningar är inte fel i sig: mänskliga Wikipediatexter och
  motioner med flera sådana fick 0. Det är i AI-text de fäller avgörandet, så bryt upp dem där.
- **Variera fundamentet där det låter naturligt.** I text med få fakta: högst hälften av meningarna med
  subjektet först (nyhetstext med tät konkretion klarade sig med hälften). Det sänker Undetectable men inte
  Grammarly, så offra aldrig den enkla meningsbyggnaden för det. Flytta fram tid
  (`I tisdags`, `Sedan hösten 2021`), plats (`På röntgen på Sahlgrenska`), objekt (`Torrfisken provade jag en
  gång`), bisats (`När leveransen börjar glida…`) eller predikativ (`Svårare är frågan om…`). Gör det där det
  låter naturligt, inte i varje mening.
- **Ingen negativ kontrast.** `inte X utan Y`, `X är inte problemet, problemet är Y`, `Förbud tror vi inte
  på. Däremot…` är den starkaste AI-markören i alla språk som har mätts. Säg Y direkt.
- **Komma bara där det behövs.** Inget komma före `och`, `men`, `för`, `så` eller `eller` mellan
  huvudsatser när meningen går att läsa utan. Är meningen så lång att den behöver kommat: dela den hellre i
  två. (Engelsk vana; se punkt 6 ovan.)
- **Inga sambandsord först i meningen** (`Dessutom`, `Samtidigt`, `Vidare`, `Därför`). Högst ett per stycke,
  helst inne i meningen.
- **Rytm per stycke.** Aldrig tre meningar i rad med ungefär samma längd. Blanda en mening på 6–10 ord med en
  på 20–35. Nyare modeller håller nästan alla meningar mellan 8 och 20 ord (AI-original 76 %, mänsklig
  svenska 60 %). När en text som klarade sig skrevs om till enbart 8–20-ordsmeningar steg Undetectable från
  16 till 28 %.
- **Variera skiljetecknen lite.** En parentes, ett kolon eller ett tankstreck per 150–200 ord, inte fler.
  Text med bara punkt och komma är ett nytt AI-tecken sedan modellerna slutade med tankstreck.
- **Inga fragment** av typen `Ingen människa alltså.` eller `Vissa mer än andra.` och inga meningar på 40+
  ord som är kommakedjor. Båda ger höga poäng.
- Retoriska frågor och kolon som "avslöjar" något: högst en per text.

### 4. Ord
Se `references/ai-markorer.md` för hela listan i nivåer. Kort version:
- **Nivå 1 (stryk alltid):** `i dagens snabbrörliga/digitala värld`, `spelar en avgörande/viktig roll`,
  `Sammanfattningsvis`, `Avslutningsvis`, `Det är viktigt att notera/komma ihåg`, `För det första/andra`,
  `när det kommer till`, `i slutändan`, `inte bara … utan även`, `navigera`, `en resa`, `djupdykning`,
  `möjliggöra`, `säkerställa`, `på ett hållbart och ansvarsfullt sätt`, `hitta en balans`, `dra nytta av
  potentialen`, `enorma möjligheter`, `betydande utmaningar`. I personliga brev även: `driven`,
  `lagspelare`, `många bollar i luften`, `lösningsorienterad`, `passion för`, `värdefull kompetens`,
  `ser fram emot möjligheten`.
- **Nivå 2 (bara ett av varje per text):** `avgörande`, `dessutom`, `samtidigt`, `tydligt`, `central`,
  `innovativ`, `hållbar`, `effektiv`, `potential`, `utmaning`, `möjlighet`, `transparens`, `främja`, `aspekt`.
- **Skriv `är` och `har`.** AI undviker dem: `fungerar som`, `utgör`, `tjänar som`, `erbjuder`, `bjuder på`,
  `kan stoltsera med`. Tillsammans med vaga källor höjde det Undetectable från 15 till 38 %.
- **Enkla verb.** `skrev` (inte `författade`), `flyttade` (inte `omlokaliserades`), `använde` (inte
  `nyttjade`), `försökte` (inte `gjorde ett försök att`), `dog` (inte `gick bort`). Enligt Wikipedia skriver människor också
  `den enda`, `den första` och `väldigt` mer än AI gör.
- Byt inte bara synonym. Skriv det som faktiskt menas (`frigöra tid för mer kreativa uppgifter` → vad
  gör man med tiden?).
- Behåll vanliga svenska småord där de hör hemma (`ju`, `väl`, `nog`, `ändå`), men strö inte ut dem för
  effekt.

### 5. Typografi (svensk, inte engelsk)
- Tankstreck: ` – ` (kort, med mellanslag), aldrig `—`. Repliker i nyhetstext börjar med `– `.
- Citattecken: `”så här”` i redigerad text. Raka `"så här"` är vanligt i snabbt skriven svenska och inget
  AI-tecken. Engelska `“så här”` är fel på svenska.
- `25 %` (mellanslag), `1 000` (mellanslag), `EU:s`, `AI:s` (kolon vid genitiv av förkortning).
- Rubriker med versal bara i första ordet och i egennamn.
- Ingen Oxford-komma före `och`.

### 6. Kontrollera
```bash
python3 scripts/sv_check.py omskriven.txt
```
Åtgärda allt i listan `åtgärder`. Krockar en rytmvarning med en Grammarly-mätning i steg 7 vinner
mätningen. Målen:
- inga nivå 1-fraser, tolkande glosor, rättande förbehåll eller negativa kontraster
- högst ett komma före konjunktion per 300 ord, och helst högst 5 komman per 100 ord (det senare är
  bara en notering: mänsklig svenska varierar 0–6)
- högst 85 % av meningarna mellan 8 och 20 ord (mänsklig svenska: 12–83 %) och inga serier av jämnlånga
  meningar
- enkel meningsbyggnad: få inskott, svansar och tredelade uppräkningar (noteringen `packad meningsbyggnad`)
- helst högst 50 % subjekt först i faktafattig text (en notering, inte ett krav)
- konkretion minst 5 och helst 7 per 100 ord (bara med sanna detaljer)

Kör också faktakontrollen mot källorna (originalet och det användaren har skrivit):
```bash
python3 scripts/sv_check.py omskriven.txt --source original.txt,uppgifter.txt
```
Den listar siffror och namn som inte finns i källorna. Listan är till för granskning: behåll en detalj bara om
du säkert vet att den stämmer (till exempel årtalet för Parisavtalet), annars stryk den. Rubrikord och
etiketter i faktarutor kan dyka upp som falsklarm. Lätt att glida på: produkttexter (funktioner som inte finns), LinkedIn
(teamritualer, kollegors namn) och rapporter (årtal som bara är gissade).

Läs sedan texten som en svensk läsare: låter något översatt? Finns det en mening som bara finns för att låta
bra? Stryk den. Arbetet är **ett** omskrivningsutkast plus **ett** rättningsvarv (och därefter högst två
Grammarly-varv i steg 7). Fler varv slätar ut texten
igen. Fyll aldrig ut en text för att den ska nå en detektors minimilängd (Smodin vill ha 1 000 tecken): mät
hellre med de andra detektorerna.

### 7. Mät mot detektorerna (valfritt)
```bash
cd scripts && node detect.js omskriven.txt   # saknas Playwright: npm i playwright@1 först
```
**Om Grammarly ger mer än 0:** mät varje stycke för sig och skriv bara om de stycken som flaggas.
```bash
node detect.js --only grammarly --paragraphs omskriven.txt
```
Verktyget mäter block: stycken under cirka 40 ord (Grammarlys minimum, rubriken räknas med) slås ihop med
nästa, eller med föregående om de står sist. Varianterna mäts som hela blocket, så som verktyget skrev ut det. Skriv tre varianter av varje flaggat block med samma fakta och ingenting nytt: en som ligger nära
originalets meningar och bara löser upp de packade konstruktionerna, och två friare. I blindtesterna var det
oftast varianten nära originalet som fick 0. Nära gränsen beter sig Grammarly nästan slumpmässigt, så det är
fler varianter som hjälper, inte en bättre teori. Mät varianterna med `node detect.js --only grammarly variant1.txt variant2.txt …`, behåll en
som får 0 och mät sedan hela texten igen. Ett block kan få en annan siffra ensamt än i hela texten, så det
är helheten som räknas. Gör högst två sådana varv. Rätta inte rytm eller ordföljd efteråt (det kan höja
Grammarly igen), bara riktiga fel. Läs texten till sist: den ska fortfarande vara bra svenska.

**Fastnar texten ändå** (alla block får 0 men helheten inte, eller inget block går ner): då är det oftast
dispositionen och inte meningarna. Det får du göra redan efter första varvet, och det räknas inte som ett av
de två. Varianter får ändra styckeindelningen. Gör om helheten enligt steg 2: ståndpunkten först, inget
för/emot-schema och en annan styckeindelning (oftast färre stycken, men att dela ett långt stycke hjälpte
också en gång). Efter omgörningen får du mäta block och göra varianter igen, högst två varv till. Det tog båda texterna som hade fastnat i testet till 0, och i nästa blindrunda
gick tre allmänna skoltexter från 100, 100 och 66 till 0 med det. Hjälper inte det:
säg till användaren vad som höll kvar poängen och var egna detaljer eller ett eget utkast skulle hjälpa mest.

I blindtestet fick fyra nya AI-texter 57, 58, 0 och 71 i Grammarly efter steg 0–6 och 0 på alla fyra efter ett
eller två varv. Undetectable sjönk samtidigt från 69–99 till 19–45. Ofta är det en enda hopklämd mening som
håller kvar ett block: `Annars använder jag AI hela tiden, Google Translate till spanskan och Spotify när jag
tränar.` gav 100, och samma stycke med en enkel sista mening gav 0.

Får texten redan 0 och användaren bara vill ha låga poäng: ändra så lite som möjligt. En 0:a tål oftast småändringar
(17 av 18 i testet), men mät igen om användaren ändrar mer än enstaka ord.

Kör ZeroGPT, Smodin, Grammarly och Undetectable via deras gratis webbsidor (som en vanlig besökare, en text i
taget, minst 1 000 tecken för Smodin). Tolkning och kända fel: `references/detektorer.md`. Copyleaks,
Pangram, GPTZero och Originality kräver konto eller captcha och får kontrolleras för hand.

Rimliga mål: 0 på ZeroGPT, Smodin och Grammarly. Under 20 % på Undetectable, vilket är samma nivå som
mänskliga svenska texter. Grammarly gav 0 på 20 av 20 mänskliga svenska texter (bloggar, forum, tidningar,
motioner) och klarar nu oftast att nå 0 med enkel meningsbyggnad och styckesvarvet ovan. Allmänna texter
utan egna detaljer (en AI-uppsats om AI) fastnade ändå på 27–100. Att alltid få exakt 0 i alla detektorer
går inte att lova: ZeroGPT ger formell mänsklig svenska upp till 96 %.

Lägg inte in dubbla mellanslag, osynliga tecken eller annat som bara lurar inläsningen. Två mellanslag efter
punkt gav 0 i Grammarly även på oredigerad AI-text, men det är ett fel i Grammarly som kan rättas när som
helst, det påverkar inte de andra detektorerna och det gör inte texten mänskligare.

## Det här fungerade inte (uppmätt, gör inte så)
| Åtgärd | Undetectable före → efter |
|---|---|
| Talspråk, slang, små bokstäver, "haha" | 81 → 59 |
| Allt i långa kommakedjor | 81 → 99 |
| Korta fragment och jag-anekdot med subjekt först | 53–63 |
| Scenöppning med klockslag och barnets namn | 62 → 65 |
| Wikipedia-stil med fakta men allmänna inledningsmeningar | 62 (ZeroGPT 76) |
| Stilputs utan nya detaljer | 63–70 |
| Alla meningar 8–20 ord, bara punkt och komma | 16 → 28 |
| `fungerar som`, `utgör`, `erbjuder` och `Experter menar` | 15 → 38 |
| Grammarly: samma AI-meningsbyggnad med enklare ord | 100 → 100 |
| Grammarly: brevet som mejl i talton, punktlista eller mer bildspråk | 65–100 |

Lägg inte heller in stavfel, särskrivningar eller osynliga tecken: andra humanizer-projekt har mätt att det
inte hjälper, och det försämrar texten.

## Genrer i korthet
- **Nyhet:** tätast konkretion, korta stycken, replik med `– `, siffror och partibeteckningar. Gav lägst poäng.
  Citat och repliker återges ordagrant. Skriv inte om dem, inte ens kommateringen.
- **Krönika/debatt:** argumentera från ett konkret fall eller en siffra, avsändare med namn och ort under
  texten, kravet med adressat och datum, men bara om användaren har gett dem. Inga "Det är dags att…".
- **Personligt brev:** arbetsgivare, ort, år, verktyg och ett resultat. En egen iakttagelse om annonsen.
  Inga egenskapslistor (`driven, strukturerad och lösningsorienterad`).
- **Skoluppsats:** egen tes tidigt, källor med namn och år, ett eget exempel. Undvik den balanserade
  "både och"-slutsatsen.
- **Blogg:** datum, platser, priser, vad som gick snett. Inga "Tips:"-listor i slutet i AI-stil.
- **Formell rapport:** behåll sakligheten men med aktiv avsändare (`Förvaltningen skickade ut…`, inte `En
  undersökning genomfördes`). Stryk `Syftet med denna rapport är att`, `Mot bakgrund av`, `rekommenderas
  att` och alla tolkningar av siffrorna. Låt tabellvärden, datum och antal bära. Sluta med vem som gör vad
  och när. Det gav 0 / 0 / 0 / 12 i testet. ZeroGPT flaggar även mänsklig formell svenska, så räkna med
  några procent där.
- **LinkedIn-inlägg:** inga `otroligt glad och stolt`, `fantastiska kollegor`, `min resa`, `nu kör vi!` och
  inga raketemojis. Börja med fakta (datum, företag, roll) och en sak du faktiskt gjorde med ett resultat.
  Tacka kort, och säg vad kollegorna lärde dig bara om användaren har berättat det.
- **Produkttext:** mått, effekt, material, pris, garanti och vad som *inte* ingår. Inga `Upptäck`,
  `perfekta kombinationen`, `den ultimata upplevelsen`, `Beställ i dag och upptäck skillnaden!`. Lägg inte
  till funktioner som tillverkaren inte har uppgett.

## Filer
- `scripts/sv_check.py` räknar markörer, ordföljd, rytm, typografi, glosor och konkretion, och listar
  med `--source` detaljer som saknas i källorna. Ingen nätåtkomst.
- `scripts/detect.js` kör de fyra gratisdetektorerna med Playwright. `--paragraphs` mäter varje stycke
  för sig i Grammarly.
- `references/ai-markorer.md` innehåller hela listan med svenska AI-markörer och ersättningar, inklusive
  det som passar svenska ur Wikipedias *Signs of AI writing* (läst december 2026).
- `references/detektorer.md` beskriver vilka detektorer som spelar roll för svenska, hur de beter sig och hur
  man läser deras siffror.
- `references/testresultat.md` innehåller alla mätningar bakom reglerna.
