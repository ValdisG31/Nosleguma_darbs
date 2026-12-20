# Lietotāja pamācība: Vakanču meklētājs

Šī pamācība izskaidro, kā lietot tīmekļa lapu un kā pievienot MCP serveri Claude.

Adreses:
- Lapa: `https://vakances-web.onrender.com`
- MCP serveris: `https://vakances-mcp.onrender.com/mcp`

Pirmā atvēršana var aizņemt līdz vienai minūtei, jo bezmaksas serveris pēc miera pamostas.

---

## 1. Lapas lietošana

### 1.1 Vakanču meklēšana
1. Atver `https://vakances-web.onrender.com/vakances`.
2. Augšējā joslā ievadi nosaukuma daļu (piemēram, `skolotājs`) vai precīzu Vakances Nr (piemēram, `261214-129`).
3. Pēc vajadzības izvēlies kategoriju vai ievadi minimālo algu (EUR).
4. Spied **Meklēt**.

Virs saraksta redzams kopējais atrasto vakanču skaits. Ja ir vairāk nekā 200, rāda tikai pirmos 200; precizē meklēšanu.

Datorā meklēšanas josla paliek augšā, ritinot sarakstu. Telefonā tā ir parastā vietā.

### 1.2 Vakances skats
Spied uz vakances nosaukuma. Skatā redzama alga, pieteikšanās termiņš, vieta, darba devējs un karte ar adresi.

- Ja darba devēja nosaukums nav redzams, rāda reģistrācijas numuru. Tas nozīmē, ka nosaukums nav pieejams atvērtajos datos.
- Ja karte rāda tikai pilsētu vai novadu, precīza adrese nav atrasta. Tas ir norādīts zem kartes.

### 1.3 Vakances saglabāšana
1. Vakances skatā spied **Saglabāt vakanci**.
2. Tu tiec pārvirzīts uz piezīmes un statusa formu.
3. Ievadi piezīmi (līdz 500 rakstzīmēm) un izvēlies statusu: `jauna`, `izskatita`, `pieteikusies` vai `noraidita`.
4. Spied **Saglabāt izmaiņas**.

Ja vakance jau ir saglabāta, tu saņem paziņojumu un tiec pārvirzīts uz tās formu.

### 1.4 Saglabāto vakanču saraksts
Atver `https://vakances-web.onrender.com/saglabatas`.

- Augšā redzams kopējais saglabāto vakanču skaits.
- Ar lauku **Visi statusi** vari filtrēt pēc statusa.
- Spied uz vakances nosaukuma, lai mainītu statusu vai piezīmi.
- Lai noņemtu vakanci no saglabātajām, formas apakšā spied **Noņemt no saglabātajām**. Pati vakance paliek sarakstā.

### 1.5 Datu atjaunošana
Dati tiek atjaunoti automātiski katru dienu. Ja vajag atjaunot tūlīt:
1. Atver `https://vakances-web.onrender.com/atjaunot`.
2. Ievadi piekļuves kodu (skat. zemāk).
3. Spied **Atjaunot tagad**.

**Kur ir piekļuves kods.** Tas ir vides mainīgā `REFRESH_TOKEN` vērtība Render serverī. Kods šajā dokumentā nav rakstīts, jo repozitorijs ir publisks.
- Ja esi izstrādātājs: Render → `vakances-web` → **Environment** → `REFRESH_TOKEN` → ikona ar aci, lai parādītu vērtību.
- Ja esi lektors vai cits lietotājs: kodu saņem no izstrādātāja personīgi. Tas nav publiski pieejams.

Ja kodu neatceries vai nezini, sazinies ar izstrādātāju. Kodu nedrīkst ievietot čatā, e-pastā bez šifrēšanas vai repozitorijā.

Pēc veiksmīgas atjaunošanas parādās paziņojums ar ierakstu skaitu. Saglabātās vakances netiek dzēstas.

---

## 2. MCP servera pievienošana Claude

Šī daļa ir nepieciešama, lai Claude varētu atbildēt uz jautājumiem par vakancēm, izmantojot lapas datus.

1. Atver **claude.ai** un pieraksties.
2. Atver **Plugins** (vai **Settings**), tad **Connectors**.
3. Spied **Add** un izvēlies **Add custom connector** (pielāgots savienotājs).
4. Aizpildi laukus:
   - **Server URL:** `https://vakances-mcp.onrender.com/mcp`
   - **Name:** `Vakances`
   - **Sign-in method:** `No sign-in` (nav vajadzīgs)
5. Spied **Add**.

Ja savienojums izdevās, savienotāja kartītē redzams **Connected** un trīs rīki:
- `meklet_vakanci` — meklē vakances pēc nosaukuma vai Vakances Nr.
- `vakances_pec_id` — atgriež vienas vakances pilnu informāciju.
- `saglabatas_vakances` — atgriež tavas saglabātās vakances.

### 2.1 Pārbaude
1. Spied **Try in chat** vai atver jaunu sarunu.
2. Pārliecinies, ka savienotājs „Vakances” ir ieslēgts šajā sarunā.
3. Uzdod jautājumu, piemēram: `Cik vakances ir ar vārdu skolotājs?`

Claude atbildē pateiks, kuru rīku izsauca un kāds bija rezultāts.

### 2.2 Jautājumu piemēri
- `Kādas skolotāju vakances ir publicētas?`
- `Kas ir vakance ar numuru 261214-129 un līdz kuram datumam var pieteikties?`
- `Kuras manas saglabātās vakances ir ar statusu „jauna”?`
- `Vai ir vakance ar nosaukumu „KOSMOSA KUĢA KAPTEINIS”?` (Claude atbildēs, ka tā nav atrasta.)

---

## 3. Kļūdu gadījumā

| Problēma | Iespējamais iemesls | Ko darīt |
|---|---|---|
| Lapa ilgi ielādējas | Bezmaksas serveris bija miegā | Uzgaidi līdz vienai minūtei un pārlādē lapu |
| Pārlūkā MCP adresē redzams `Not Acceptable: Client must accept text/event-stream` | Tā ir normāla atbilde, jo pārlūks nav MCP klients | Nekas nav jādara. Pievieno adresi Claude |
| Claude nerāda savienotāja rīkus | Savienotājs nav ieslēgts šajā sarunā | Atver jaunu sarunu un pārbaudi, vai „Vakances” ir ieslēgts |
| Claude atbild bez rīka izsaukuma | Claude nolēma neizmantot rīku | Pajautā tieši: „Izmanto vakances savienotāju” |
| Claude atrod citu skaitu nekā lapa | Claude skaitu neņēma no rīka (vecā versija vai pats izrēķināja) | Pajautā: „Cik ir kopā atrasts?” un pārbaudi, vai atbildē ir `kopa_atrasts`; ja nav, atver jaunu sarunu |
| Claude atrod vakances, kuru nav lapā | Claude pārtulkoja vaicājumu (piemēram, „jūrnieks” → „jūras”) | Lapā meklē precīzāku vārdu |
| Lapā nav darba devēja nosaukuma | Atvērtajos datos nav šī darba devēja | Tas ir normāli. Redzams reģistrācijas numurs |
| Lapā nav kartes | Adrese nav atrasta vai vakancei nav adreses | Pārlādē lapu. Ja tā nav, adrese nav atrodama |
| Atjaunošanā kļūda „Nepareizs piekļuves kods” | Ievadīts nepareizs kods | Pārbaudi kodu ar izstrādātāju |
| Atjaunošana paziņo „Atjaunošana nav konfigurēta” | Serverī nav uzstādīts piekļuves kods | Sazinies ar izstrādātāju |
| Saglabātā vakance nav redzama sarakstā | Lapa nav atjaunināta | Pārlādē lapu. Ja tā nav, pārbaudi filtru „Visi statusi” |

Ja problēma nav šajā tabulā, atver lapu un Claude, ieraksti, ko darīji, un nosūti šo informāciju izstrādātājam.
