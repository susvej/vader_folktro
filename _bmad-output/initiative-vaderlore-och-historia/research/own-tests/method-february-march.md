# Mild februari, kall mars: metodblad för granskning

Vi har prövat ett väderordspråk mot Uppsalas temperaturserie och vill att någon som kan klimatdata och statistik letar fel innan vi litar på svaret. Frågorna till dig står sist.

## Påståendet

- Ordspråket: ”Om februari är mild, kan man vänta många frostnätter, när våren kommer.” Varianter finns på bland annat tyska, polska och engelska.
- Det vi prövar: *Efter en februari som är varmare än normalt är mars oftare kallare än normalt än efter andra februarimånader.*
- Ordspråken talar om frost under våren. Vi prövar medeltemperaturen i mars. Det är vårt val, inte ordspråkets ordalydelse.

## Data

- Uppsalas dygnsmedeltemperatur från 1722, den stadskorrigerade kolumnen (SMHI:s öppna data, bearbetad av H. Bergström, Uppsala universitet; Bergström & Moberg 2002, *Climatic Change* 53:213–252). CC BY 4.0.
- 304 år, 1722–2025. Inget år utelämnat.

## Val, och varför

| Val | Skäl |
|---|---|
| Normalvärde: medelvärdet av de 30 omgivande åren (15 före, 15 efter, året självt borträknat; i seriens ändar de 30 närmaste) | ”Mild” betyder mild för sin tid. Ett fast normalvärde skulle blanda in uppvärmningen: sena år skulle oftare räknas som varma i båda månaderna. |
| Tecken: februaris medeltemperatur över normalvärdet | Enklast möjliga gräns, utan frihet att välja tröskel efteråt. |
| Utfall: mars medeltemperatur under normalvärdet | Samma gräns. |
| Mått: skillnaden i andel kalla marsmånader, inte en korrelation | Ordspråket är ett om–så-påstående, och måttet går att förklara för en läsare. |
| Holms korrektion över fyra test | Fyra ordspråk prövades i samma omgång. |

Påståendet, gränserna och beslutsregeln skrevs ned i `tests.toml` och lades i versionshanteringen innan något resultat räknades fram. Ingen tröskel har ändrats efteråt.

## Formler

Med a = år med mild februari och kall mars, b = mild februari utan kall mars, c = ej mild februari och kall mars, d₀ = varken eller:

- p₁ = a/(a+b), p₀ = c/(c+d₀), skillnad d = p₁ − p₀.
- Wilsons intervall för en andel p av n, med z = 1,96: [p + z²/2n ± z·√(p(1−p)/n + z²/4n²)] / (1 + z²/n). För p₁ ger det (l₁, u₁), för p₀ (l₀, u₀).
- Newcombes intervall (metod 10): nedre gräns d − √((p₁−l₁)² + (u₀−p₀)²), övre gräns d + √((u₁−p₁)² + (p₀−l₀)²).
- p-värde: Fishers exakta test, tvåsidigt.
- Perioder (till och med 1900 mot från 1961): z = (d_tidig − d_sen) / √(s²_tidig + s²_sen), där s² = p₁(1−p₁)/n₁ + p₀(1−p₀)/n₀. Tvåsidigt, Holm över fyra test.

Beslutsregel, prövad i ordning: **Stämmer** om d ≥ +10 procentenheter och korrigerat p < 0,05. **Stämmer delvis** om d > 0 och p < 0,05 (före eller efter korrektion). **Stämmer inte** om intervallets övre gräns ligger under +15, eller om d < 0 med korrigerat p < 0,05. Annars **Kan ej avgöras**.

## Siffror

| | Kall mars | Inte kall mars | Summa |
|---|---|---|---|
| Mild februari | 46 | 121 | 167 |
| Ej mild februari | 90 | 47 | 137 |

| Prövning | År | Kall mars efter mild februari | Annars | Skillnad | 95 % intervall |
|---|---|---|---|---|---|
| Uppsala 1722–2025 (avgör) | 304 | 27,5 % | 65,7 % | −38,1 | −47,8 till −27,2 |
| Stockholm från 1756 | 271 | 27,3 % | 71,9 % | −44,6 | −54,3 till −33,1 |
| Uppsala, hela våren mars–maj | 304 | 31,1 % | 67,2 % | −36,0 | −45,8 till −25,0 |
| Uppsala till och med 1900 | 179 | 25,8 % | 65,9 % | −40,1 | −52,2 till −25,7 |
| Uppsala från 1961 | 65 | 29,7 % | 60,7 % | −31,0 | −50,9 till −6,6 |

p under 0,001 för huvudprövningen, även efter korrektion. Skillnaden mellan perioderna kan vara slump (p = 0,51 före korrektion, 1,00 efter).

**Slutsats:** Stämmer inte. Sambandet går tvärt emot ordspråket: efter en mild februari blir mars oftare mild.

## Svagheter vi känner till

- **Månad mot månad.** Februari och mars ligger intill varandra, så att värme håller i sig från slutet av februari in i mars räcker som förklaring till resultatet. Vi har inte prövat med ett glapp mellan perioderna.
- **Frost är inte prövad.** Ordspråket kan mena frostskador på tidigt uppvaknad växtlighet: efter en mild vinter skadar även en normal frost mer. Det säger testet ingenting om.
- **Fel klimat för vissa varianter.** Ordspråken kommer till stor del från Tyskland, Polen och England. Vi mäter i Uppsala och Stockholm, som dessutom inte är oberoende av varandra.
- **Kalendern.** Serien har nya stilens datum. Ordspråk från före kalenderbytet avsåg dagar ungefär elva dagar senare. Vi har inte prövat en förskjuten variant för det här ordspråket.
- **Gamla mätningar** är osäkrare än nya, och stadskorrektionen är en skattning.
- **Åren behandlas som oberoende** i Fishers test och i intervallet.
- **Tvådelningen** kastar bort hur milt eller kallt det var.

## Frågor till dig

1. Räcker ett glidande 30-årsmedel för att ta bort trenden, eller finns bättre val för en så lång serie?
2. Är mars medeltemperatur en rimlig tolkning, eller borde vi räkna frostnätter (dygnsminimum, som vi inte har i den här serien)?
3. Är det missvisande att säga ”Stämmer inte” när resultatet kan förklaras av att vädret håller i sig?
4. Ser du något annat fel?
