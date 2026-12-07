# Testresultat (november–december 2026)

Alla siffror är AI-poäng i procent (0 = mänsklig, 100 = AI) från gratisversionerna av detektorerna, körda med
`scripts/detect.js`. Smodin-värdet är `completelyGeneratedProbability`, inte teasersiffran på sidan. Texterna
är 130–260 ord. Varje text har körts en gång, så enskilda siffror har brus. Läs mönstren, inte decimalerna.

## Baslinje

AI-texter skrevs av en språkmodell i standardstil (uppsats om AI, debattartikel om skärmtid, personligt brev,
nyhet om lånecyklar, reseblogg). Mänskliga texter är riksdagsmotioner från 2016/17 och svenska
Wikipediaversioner från 2017–2019.

| Text | ZeroGPT | Smodin | Grammarly | Undetectable |
|---|---|---|---|---|
| AI uppsats | 100 | 100 | 45 | 99 |
| AI debatt | 100 | 0 | 43 | 99 |
| AI brev | 97 | 100 | 0 | 99 |
| AI nyhet | 100 | 47 | 20 | 99 |
| AI blogg | 91 | 55 | 0 | 99 |
| Mänsklig: 4 motioner | 0, 96, 32, 96 | 0, 0, 0, 0 | 0, 0, 0, 0 | 18, 2, 18, 51 |
| Mänsklig: 4 Wikipedia | 91, 61, 18, 90 | 0, 0, 0, – | 0, 0, 0, 28 | 3, 17, 2, 13 |

En lokal Binoculars-detektor (Qwen3-1.7B, bas mot instruct) skiljde inte svenska AI-texter från mänskliga
(0,92–1,03 mot 0,94–1,04) och används inte.

## Omskrivning 1: stilputs (AI-fraser bort, personlig röst, frågor, parenteser)

| Text | ZeroGPT | Smodin | Grammarly | Undetectable |
|---|---|---|---|---|
| uppsats | 0 | 0 | 0 | 81 |
| debatt | 0 | 0 | 0 | 78 |
| brev | 91 | 0 | 33 | 77 |
| blogg | 0 | – | 0 | 56 |
| nyhet | 0 | – | 0 | 39 |

Slutsats: stilputs räcker mot ZeroGPT, Smodin och Grammarly men inte mot Undetectable.

## Kontrollerade varianter av samma uppsats (Undetectable)

| Variant | ZeroGPT | Grammarly | Undetectable |
|---|---|---|---|
| A: omskrivning 1 | 0 | 0 | 81 |
| B: utan tankstreck, kolon och frågor | 21 | 0 | 61 |
| C: talspråk, slang, små bokstäver | 0 | 0 | 59 |
| D: allt i långa kommakedjor | 43 | 0 | 99 |
| E: formellt och faktatätt | 100 | 33 | 67 |
| G: B utan tes och slutsats | 0 | 0 | 72 |
| F: jag-anekdot, korta meningar | 0 | 34 | 58 |
| F2: anekdot med fler konkreta detaljer | 0 | 0 | 53 |
| F3: anekdot, medellånga meningar, subjekt först | 0 | 0 | 63 |
| **F4: F3 med framflyttade led (V2)** | 0 | 38 | **20** |
| F5: F3 som krönika | 0 | 36 | 41 |
| **E2: krönika, konkret fall, V2, siffror** | 0 | 0 | **15** |
| W: Wikipedia-stil | 76 | 36 | 62 |
| **N2: nyhet, tät konkretion** | 0 | 0 | **12** |

## Omskrivning 2–5: alla regler tillämpade

| Text | ZeroGPT | Smodin | Grammarly | Undetectable | Konkretion/100 ord |
|---|---|---|---|---|---|
| nyhet v2 | 0 | – | 0 | 10 | 17 |
| blogg v2 | 0 | 0 | 0 | 16 | 7,5 |
| uppsats v2 | 0 | 0 | 0 | 41 | 5,0 |
| brev v2 / v3 | 0 / 0 | 0 / 0 | 35 / 33 | 30 / 28 | 5 |
| debatt v2 / v3 | 0 / 0 | 0 / 0 | 25 / 21 | 69 / 62 | 4,5–5,7 |
| debatt v4 (scenöppning, personlig röst) | 0 | 0 | 34 | 65 | 7,6 |
| **debatt v5 (faktatät, avsändare, krav med datum)** | 0 | 0 | 30 | **17** | 13,7 |
| debatt utan nya fakta | 0 | 0 | 0 | 70 | 0 |
| uppsats utan nya fakta | 23 | 0 | 0 | 63 | 1,6 |

## Grammarly (gamla modellen, november): ablation på ett stycke i brevet

| Stycke 2 skrivet som | Grammarly |
|---|---|
| tre medellånga påståenden | 33 |
| sex korta meningar | 28 |
| vardagsord | 30 |
| fler konkreta detaljer | 30 |
| **en lång mening med parentes och tankstreck** | **0** |
| stycket struket | 0 |

## Blindtest: en ny agent med bara skillen

Fem nya AI-texter i andra genrer. En agent som inte sett testerna fick SKILL.md, texterna och användarens
svar på detaljfrågan (inga detaljer för uppsatserna). Siffror: ZeroGPT / Smodin / Grammarly / Undetectable.

| Text | AI-original | Efter skillen |
|---|---|---|
| Doktor Glas (skoluppgift, inga detaljer) | 100 / 100 / 22 / 78 | 13 / 0 / 15 / 27 |
| LinkedIn (detaljer) | 100 / – / 0 / 99 | 16 / 0 / 0 / 46 |
| Produkttext (detaljer) | 76 / – / 0 / 84 | 0 / 0 / 0 / 46 |
| Klimatuppsats (inga detaljer) | 100 / 51 / 18 / 99 | 40 / 0 / 51 / 77 |
| Enkätrapport (detaljer) | 100 / 50 / 49 / 99 | 46 / 0 / 48 / 68 |

Uppföljning för hand:

| Ändring | Resultat |
|---|---|
| Rapporten utan tolkande glosor, aktiv avsändare, utan "Syftet var", sista stycket = vem gör vad | 0 / 0 / 0 / 12 |
| Klimatuppsatsen utan glosor (bara allmänkunskap: IPCC, Parisavtalet, 2045) | 51 / 0 / 0 / 73 |
| Klimatuppsatsen med två egna detaljer från eleven (skyfallet i Gävle 2021, solceller hemma) | 27 / 0 / 0 / 47 |

Andra blindrundan, ny agent med den uppdaterade skillen (– = under Smodins gräns på 1 000 tecken):

| Text | Runda 1 | Runda 2 |
|---|---|---|
| LinkedIn | 16 / 0 / 0 / 46 | 0 / – / 0 / 41 |
| Produkttext | 0 / 0 / 0 / 46 | 0 / 0 / 0 / 45 |
| Enkätrapport | 46 / 0 / 48 / 68 | 0 / – / 21 / 39 |
| Klimatuppsats (inga detaljer) | 40 / 0 / 51 / 77 | 79 / 0 / 30 / 62 |

Under rättningsvarvet strök agenten på egen hand detaljer som den hade hittat på i första utkastet
(funktioner hos bryggaren, lunchställen och lägenhet i LinkedIn-inlägget). Det var faktakontrollen som
fångade dem.

Efter första blindrundan fick skillen regeln om tolkande glosor, genreråd för LinkedIn, produkttext och rapport och
faktakontrollen `--source`.

## December 2026: Wikipedias nya lista och Grammarlys nya modell

Wikipedias *Signs of AI writing* uppdaterades under hösten 2026 med drag från nyare modeller. Tre av dem
testades genom att föra in dem i texter som redan klarade sig (ZeroGPT / Smodin / Grammarly / Undetectable):

| Test | Före | Efter |
|---|---|---|
| T1: bloggen med alla meningar 8–20 ord, bara punkt och komma | UD 16 | 0 / 0 / 100 / 28 |
| T2: rapporten med fyra rättande förbehåll (`bör ses som … snarare än`, `visar inte att`) | UD 12 | 0 / 0 / 83 / 18 |
| T3: krönikan med `fungerar som`, `utgör`, `erbjuder`, `Experter menar`, `flera studier` | UD 15 | 0 / 0 / 77 / 38 |

Alla tre höjde Undetectable. Reglerna fick plats i skillen.

### Grammarly bytte modell

I december 2026 svarade Grammarly med en totalsiffra utan markerade stycken. Samma texter som tidigare:

| Grupp | Grammarly nu | Grammarly i november |
|---|---|---|
| Mänsklig svenska (4 motioner, 4 Wikipedia) | 0 på alla 8 | 0–28 |
| AI-original | 52–100 | 0–45 |
| Omskrivning 1 | 74–100 | 0–33 |
| Kontrollerade varianter (A–W, E2) | 26–100, de flesta 100 | 0–38 |
| Blindtest runda 1 / runda 2 | 0–100 / 100 på alla fyra | 0–51 |

Ablation på bloggen (omskrivning 1, Grammarly 100):

| Variant | Grammarly | Undetectable |
|---|---|---|
| små bokstäver i meningsbörjan | 0 | – |
| inga komman alls | 0 | 8 |
| allt på en rad | 48 | – |
| slarvig (C) | 26 | – |
| stavfel | 51 | – |
| små bokstäver + talspråk | 32 | – |
| talspråk | 100 | – |
| bara första halvan | 100 | – |

Små bokstäver och stavfel gör texten sämre och används inte. Komman visade sig vara spåret.

### Komma före konjunktion

| Korpus | Komma före och/men/för/så/eller per 1 000 ord | Andel `och` med komma före |
|---|---|---|
| Mänsklig svenska | 1,2 | 3 % |
| AI-original | 4,0 | 10 % |
| Våra omskrivningar | 13,6 | 39 % |

Totalt antal komman per 100 ord: mänsklig 2,8, omskrivningar 4,3. Andel meningar på 8–20 ord: AI-original
76 %, mänsklig 60 %. Parentes, kolon eller tankstreck per 100 ord: mänsklig 0,44, AI 0,17.

Samma texter med bara kommat före konjunktion struket (1–5 komman per text):

| Text | Grammarly före → efter | Undetectable före → efter |
|---|---|---|
| E2 krönika | 75 → 0 | 15 → 10 |
| nyhet | 74 → 0 | 10 → 9 |
| blogg (alla komman) | 100 → 0 | 16 → 8 |
| produkttext, runda 2 | 100 → 21 | 45 → 23 |
| klimatuppsats, runda 2 | 100 → 30 | 62 → 55 |
| debatt v5 | 55 → 55 | – |
| rapport, runda 2 | 100 → 57 | – |
| LinkedIn, runda 2 | 100 → 73 | – |
| rapport, uppföljning (före ej mätt med nya modellen) | – → 79 | – |
| brev | 100 → 100 | – |
| blogg, bara `, och` struket / bara `, men` och `, för` struket | 100 → 33 / 73 | – |

Kommaregeln sänkte Grammarly på sju av tio texter och Undetectable på alla fem som mättes. 0 i Grammarly går
inte att lova längre.

## December 2026, del 2: vad Grammarly reagerar på

Grammarly kördes via sin webbsida med `detect.js` (en ny sida per text). Samma text gav samma siffra varje
gång.

### Mänsklig svenska

Tolv nya mänskliga texter från Språkbankens korpusar (Bloggmix 2012 och 2015, Familjeliv, Flashback, GP 2010),
130–330 ord, med stavfel och allt: **0 på alla tolv.** Tillsammans med de åtta motionerna och
Wikipediatexterna blir det 0 på 20 av 20.

### Siffran är en andel

| Blandning (GP-krönika + brev skrivet av AI) | Grammarly |
|---|---|
| bara brevet | 100 |
| krönikan + 1 eller 2 AI-meningar | 0 |
| krönikan + 4 AI-meningar (cirka 30 % av texten) | 28 |
| hälften av varje, i två block eller varannan mening | 44–49 |

Grammarly bedömer texten i block och anger hur stor andel som ser AI-skriven ut. En eller två AI-meningar
mitt i mänsklig text syns inte alls, troligen för att blocket då domineras av den mänskliga texten. Tre
godkända omskrivningar plus ett AI-original (721 ord, 20 % AI) gav 16. Ingen enskild mening i brevet avgjorde: att ta bort vilken
som helst av elva meningar gav fortfarande 100.

### Ytändringar

| Ändring | brev | LinkedIn | rapport |
|---|---|---|---|
| ingen | 100 | 73 | 79 |
| två mellanslag efter punkt | 0 | 0 | 35 |
| små bokstäver i meningsbörjan | 100 | 73 | 35 |
| inga komman | 100 | 33 | 35 |
| utropstecken eller tre punkter i tre meningar | 100 | 33 | 79 |
| allt i ett stycke | 100 | 73 | 62 |
| varje mening på egen rad eller som eget stycke | 100 | 71 | 79 |
| smiley, semikolon, mellanslag i radslut | 100 | 73 | 79 |

Två mellanslag efter punkt gav också 0 på oredigerade AI-texter (brev 73 → 0, nyhet 52 → 0, debatt
100 → 34). Det är ett fel i hur Grammarly läser in texten och används inte i skillen. Ett enda utbytt
skiljetecken kunde flytta LinkedIn-texten från 73 till 33: blocken ligger nära gränsen.

### En människas utkast, putsat av AI

| Text | Lätt putsad (stavning, komman) | Putsad (tydligare meningar, samma ordning och ordval) | Omskriven av AI med samma innehåll |
|---|---|---|---|
| Flashback, resor | 0 | 0 | 100 |
| Blogg 2012 | 0 | 0 | 58 |
| GP-krönika | – | 0 | 42 |

Stödord gjorda av samma texter och utskrivna nära användarens ord: 0, 0 och 53.

### En mening kan avgöra ett stycke

I Pattaya-texten gav första stycket ensamt 100. Byte av en mening i taget mellan den flaggade och en ren
version visade att bara den sista meningen spelade roll:

| Sista meningen | Grammarly |
|---|---|
| Det är lugnare där, bättre vatten och mindre ryssar, även om de hittar dit också. | 100 |
| Det är lugnare där och bättre vatten och mindre ryssar, även om de hittar dit också. | 0 |
| Det är lugnare där, bättre vatten och mindre ryssar. | 0 |
| Jag tycker det är lugnare där, bättre vatten och mindre ryssar, även om de hittar dit också. | 100 |
| Det är lugnare där och bättre vatten, även om ryssarna hittar dit också. | 100 |
| Vattnet är bättre och det är lugnare, även om ryssarna hittar dit också. | 0 |
| Det är lugnare där och vattnet är bättre. Ryssarna har visserligen hittat dit också, men de är färre. | 0 |

### Meningsbyggnad eller ordval

Brevets andra stycke (67 ord, mätt ensamt):

| Variant | Grammarly |
|---|---|
| original: `…på Kodkraft i Örebro, ett IT-bolag med ett åttiotal anställda`, `…till Jira, ett arbete som jag fick leda och som tog…` | 100 |
| utan inskott, utan uppräkningar, eller utan båda | 100 |
| enkel byggnad (`Jag har jobbat på Kodkraft… Företaget har… Jag ledde det och det tog…`) | 0 |
| enkel byggnad med originalets ord | 0 |
| originalets byggnad med enkla ord | 100 |
| enkel byggnad med komma före `och` | 0 |
| enkel byggnad med framflyttade led | 0 |

### Enkel meningsbyggnad på hela texter

| Text | Före (ZeroGPT / Grammarly / Undetectable) | Enkel byggnad |
|---|---|---|
| brev (omskrivning från november) | – / 100 / 28 | 0 / 0 / 14 |
| LinkedIn (blindrunda 2, Grammarly efter kommaregeln) | 0 / 73 / 41 | 0 / 0 / 33 |
| rapport, sex korta stycken | 0 / 79 / 39 | 0 / 79 / 21 |
| rapport, tre långa stycken | | – / 0 / – |
| rapport som mejl i talton / som punktlista | | – / 65 / – , – / 74 / – |
| produkttext (från AI-original) | 76 / 100 / 84 | 0 / 0 / 38 |
| klimatuppsats (från blindrunda 2) | 79 / 100 / 62 | – / 29 / 27 |
| debattartikel (från AI-original, inga detaljer) | 100 / 100 / 99 | – / 75 / 54 |
| uppsats om AI, skriven direkt i enkel stil (inga detaljer) | – | – / 100 / 35 |

Styckesvarvet (`detect.js --paragraphs`, tre varianter per flaggat stycke, bara enkel byggnad och samma
fakta): en eller två av tre varianter fick 0.

| Text | Efter ett varv (ZeroGPT / Grammarly / Undetectable) |
|---|---|
| klimatuppsats | 35 / 0 / 14 |
| debattartikel | 0 / 0 / 54 |
| uppsats om AI | – / 27–100 / 39 |

Texter utan egna detaljer är fortfarande svårast, nu i båda de starka detektorerna.

Bara meningsbyggnaden ändrad i två AI-original, klyschorna kvar: brev 73 → 29, nyhet 52 → 51 i Grammarly
(Undetectable 83 och 74). Strukturen räcker inte ensam. Resten av skillen behövs.

En uppsats om AI med påhittade elevdetaljer (simulerade svar på detaljfrågan) fick 100 / Undetectable 57.
Första stycket fastnade på 100 i tre varianter. Det var inte ämnet: bara den sista meningen, `Annars använder
jag AI hela tiden utan att tänka på det, Google Translate till spanskan och Spotify när jag tränar.`, avgjorde.
Med en enkel sista mening fick stycket 0. Ihopsatt med ett godkänt andra stycke fick hela texten ändå 44,
eftersom blocken delas annorlunda i hela texten.

### Blindrunda 3

En ny agent fick bara den uppdaterade skillen (enkel meningsbyggnad, `--paragraphs`-varvet) och fyra nya
AI-texter, utan extra detaljer. Siffror: ZeroGPT / Grammarly / Undetectable.

| Text | AI-original | Efter steg 0–6 (bara Grammarly) | Efter 1–2 Grammarly-varv |
|---|---|---|---|
| nyhet, cykelbana | 97 / 70 / 85 | – / 57 / – | 52 / 0 / 45 |
| personligt brev, lager | 64 / 61 / 74 | – / 58 / – | 0 / 0 / 32 |
| blogg, Lissabon | 52 / 0 / 69 | – / 0 / – | 0 / 0 / 19 |
| krönika, samtalston | 95 / 54 / 99 | – / 71 / – | 0 / 0 / 26 |

Grammarly-värdena efter omskrivningen mättes om oberoende. Utan varvet hade krönikan blivit sämre än
originalet i Grammarly. Agenten hittade inga påhittade fakta (`--source`) och behöll repliken ordagrant.

Hur stabil är en 0:a? Sex småändringar var i tre av texterna (ett ord eller en fras utbytt, till exempel
`jobbar` → `arbetar`, `Lamporna` → `Belysningen`): 17 av 18 låg kvar på 0. En gick till 30
(`kommer att ha nytta av den i vardagen` → `får det lättare i vardagen`). Mät igen efter egna ändringar.

### Blindrunda 4: skoltexter utan detaljer

Samma upplägg som runda 3, men tre allmänna skoltexter och en elev utan egna detaljer. ZeroGPT / Grammarly /
Undetectable.

| Text | AI-original | Efter skillen (agent) | Mallen bruten för hand, samma fakta |
|---|---|---|---|
| uppsats, sociala medier | 97 / 100 / 99 | 17 / 70 / 52 | – / 0 / 26 och – / 0 / 33 |
| debattinlägg, skolmat | 23 / 0 / 78 | 0 / 0 / 64 | |
| argumenterande, fyradagarsvecka | 77 / 100 / 84 | 0 / 28 / 45 | – / 0 / 23 och – / 46 / 24 |

Agenten behöll dispositionen inledning → för → emot → slutsats. I uppsatsen fick inget block 0 efter två
varv, och i den argumenterande texten fick varje block 0 men helheten 28. När innehållet skrevs om i två
stycken med ståndpunkten först och motargumentet inbakat fick tre av fyra versioner 0. Debattinläggets
original fick redan 0, och agentens första utkast höjde det till 38 innan varvet tog ner det igen.

### Blindrunda 5: samma upplägg efter mallregeln

Tre nya allmänna skoltexter, ny agent med regeln att bryta dispositionen även utan detaljer. ZeroGPT /
Grammarly / Undetectable, mätt om oberoende.

| Text | AI-original | Efter skillen |
|---|---|---|
| mobilförbud i skolan | 100 / 100 / 79 | 0 / 0 / 44 |
| varför unga läser mindre | 97 / 100 / 99 | 55 / 0 / 44 |
| kärnkraft | 100 / 66 / 99 | 82 / 0 / 70 |

Grammarly gick till 0 på alla tre. Mobiltexten fastnade på 35 trots att varje block fick 0 och gick till 0
först när den skrevs om som ett stycke med ståndpunkten först. Undetectable och ZeroGPT ligger kvar högt
när det inte finns några egna detaljer, precis som tidigare.

### Blindrunda 6: blandade genrer

| Text | AI-original | Efter steg 0–6 (bara Grammarly) | Efter skillen |
|---|---|---|---|
| mejl till kollegor | 90 / 27 / 99 | – / 63 / – | 0 / 0 / 80 |
| projektrapport | 96 / 45 / 59 | – / 100 / – | 16 / 0 / 30 |
| restaurangrecension | 49 / 63 / 86 | – / 0 / – | 0 / 0 / 45 |
| uppsats, 317 ord | 98 / 55 / 86 | – / 100 / – | 82 / 0 / 76 |

Grammarly 0 på alla fyra efter ett eller två varv (uppsatsen dessutom en omgörning av dispositionen).
Utkasten som hackade upp texten i korta meningar låg högre än originalen. I varvet var det varianterna som
låg närmast originalets meningar som fick 0. Uppsatsen krympte från 317 till 212 ord och tappade en poäng.

## Mönster

1. Konkretion under 3 per 100 ord gav 53–99 i Undetectable oavsett stil. Över 10 gav 10–17.
2. Samma innehåll med framflyttade led: 63 → 20.
3. Slang, fragment, scenöppningar och kommakedjor gav inte lägre poäng.
4. ZeroGPT flaggar formell svenska, även mänsklig. Grammarly flaggade stycken med jämn rytm fram till
   december 2026. Den nya modellen reagerar på AI:s packade meningsbyggnad (inskott, svansar, uppräkningar)
   och på komma före konjunktion, inte på ordval.
5. Tolkande glosor efter varje fakta håller kvar höga poäng även i faktatät text.
6. Text som bara bygger på allmänkunskap (klimat, AI) är svårast. Egna detaljer hjälper mest.
7. Ingen variant fick 0 i Undetectable. Mänsklig svensk text får 2–18 där.
8. Wikipedias drag från 2026 (8–20-ordsmeningar, rättande förbehåll, `fungerar som`, vaga källor) höjde
   Undetectable med 6–23 procentenheter när de fördes in i texter som klarade sig.
9. En människas eget utkast som AI bara putsar får 0 i Grammarly. Samma innehåll omskrivet av AI får 42–100.
10. AI:s disposition (inledning, för, emot, balanserad slutsats) håller kvar Grammarly även när varje mening är enkel. Bryt den även utan nya detaljer.
11. Enkel meningsbyggnad betyder upplösta inskott och svansar, inte korta meningar. Uppstyckad text höjde Grammarly.
