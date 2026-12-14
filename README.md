# Lampada robot "Moka" — 5 assi, tutto PLA

Braccio-lampada a 5 gradi di libertà a forma di moka, derivato da [LeLamp](https://github.com/humancomputerlab/LeLamp) (GPL-3.0).
Base = caldaia (servo J1) sopra un plinto con l'elettronica. Braccio + testa = parte alta della moka.
Luce: anello WS2812 da 12 LED (ø40/ø25) + lampadina centrale ø15×35 (fissata con colla a caldo).

<p align="center">
  <img src="docs/assieme_iso.png" width="48%" alt="Assieme nella posa di lavoro">
  <img src="docs/assieme_lato.png" width="48%" alt="Vista laterale">
</p>

Arancio = pezzi removibili (coperchi e guance posteriori), blu = flange folli, giallo = lampadina.
Immagini rigenerabili con `scripts/render_readme.py`.

## ⚠️ Revisione viti (14/12/2026) — cosa è cambiato

Modello e STL **non sono cambiati**: le parti già stampate restano valide. Sono cambiate solo le indicazioni su viti e montaggio, ricontrollate sulle sedi reali del modello e sul [datasheet Feetech STS3215](https://core-electronics.com.au/attachments/uploads/sts3215-smart-servo-datasheet-translated.pdf).
Nel resto del README le righe cambiate sono marcate con **🔄**.

| # | Prima | Ora | Perché |
|---|---|---|---|
| 1 | Flange: 28× M3×8 | **Flange motrici: 16× M3×8. Flange folli: 12× M3×10.** Viti metriche, non autofilettanti | Le flange sono in alluminio con fori filettati M3 (datasheet). Sulle guance posteriori ci sono 8 mm di plastica sotto la testa: una M3×8 non arriverebbe alla flangia. Non usare M3×12 sulle folli: toccherebbe il corpo del servo |
| 2 | Servo → alloggio: 36× M2×8, "teste svasate a filo" | **36× autofilettanti PA 2,0×8, testa bombata ø ≤ 4,2** | Il datasheet prevede viti autofilettanti PA2.0 nei fori del corpo. Le sedi stampate sono lamature cilindriche ø4,4 × 2 mm, non svasature |
| 3 | Guancia posteriore testa: 2,5×10 | **2,5×14** | Sotto la testa ci sono 7,6 mm (colletto + fondo del bricco): con ×10 la vite farebbe presa per soli 2,4 mm |
| 4 | Caldaia → plinto e supporto J1 → plinto: 3×12 | **3×8** | Fondo del plinto spesso 3 mm, foro pilota profondo 6–7 mm: con ×12 la vite va a fondo |
| 5 | Guance J2 → piatto rotante: 3×12 | **3×10** | Piedino da 4 mm + foro pilota da 7 mm |
| 6 | Coperchio Link1: 4× 3×12 | **2× 3×10 (vicino a J3) + 1× 3×8 (in basso, lato −X). La quarta vite non va messa** | La vite in basso sul lato +X cade nell'apertura del condotto cavi: dietro non c'è plastica da stringere |
| 7 | Coperchio plinto: 4× 3×12 da sotto | **4 viti da legno svasate ø3, da sotto la tavola di legno, passanti nel coperchio fino alle colonnine del plinto** | Il coperchio non ha svasature: con le teste sotto, il plinto non appoggerebbe piatto sulla tavola. Così la stessa vite fissa tavola, coperchio e plinto |
| 8 | "M3 / M2.5 autofilettante" senza altri dettagli | Tipo di vite, testa e lunghezza indicati per ogni sede (sezione **Viti**) | Mancavano le indicazioni per comprarle |
| 9 | Nessuna verifica sulla vite centrale della flangia motrice | **Verifica prima del montaggio** (sezione **🔄 Verifica: vite centrale della flangia motrice**), con soluzione a trapano sulle parti già stampate | La testa della M3×6 centrale sporge dalla flangia: sul piatto J1 c'è solo 0,5 mm di spazio, sulle guance un incavo di 1,6 mm |

## File

| File | Contenuto |
|---|---|
| `scripts/build_moka_lamp.py` | Generatore parametrico: costruisce tutti i pezzi, fa le verifiche, salva `moka_lamp.FCStd` |
| `ref/ST3215.step` | Modello del servo Feetech STS3215 (da LeLamp), usato dallo script |
| `scripts/render_readme.py` | Rigenera le immagini in `docs/` |
| `scripts/export_stl.py` | Sceglie l'orientamento di stampa di ogni pezzo e scrive gli STL in `stl/` |
| `moka_lamp.FCStd` | Assieme FreeCAD nella posa di lavoro |
| `stl/*.stl` | 19 pezzi, già orientati e appoggiati sul piatto |
| `report_verifiche.txt` | Esito di tutte le verifiche (rigenerato a ogni build) |
| `report_stampa.txt` | Orientamento, ponti e sbalzi di ogni pezzo |
| `lista_viti.txt` | Viti e lunghezze dei cavi |

Rigenerare (se il repo non è in `/home/giulia/cad/moka_lamp`, imposta prima `export MOKA_DIR=/percorso/del/repo` e cambia il percorso nei comandi):
```
freecad.cmd -c "exec(open('/home/giulia/cad/moka_lamp/scripts/build_moka_lamp.py').read())"
freecad.cmd -c "exec(open('/home/giulia/cad/moka_lamp/scripts/export_stl.py').read())"
```
Le quote principali sono nel dizionario `P` all'inizio dello script, per esempio posa `q1..q5`, `l1`/`l2` = 110 mm, plinto 150 mm e giochi.
In FreeCAD le parti arancioni sono i pezzi removibili. Nel gruppo `Riferimenti` ci sono servo (nero), flange motrici (rosso), flange folli (blu), spine dei connettori, elettronica, anello LED e lampadina. Questi riferimenti non si stampano.

## Cinematica

| Giunto | Movimento | Campo libero (verificato in CAD) |
|---|---|---|
| J1 | rotazione base | ±150° (limite dovuto ai cavi, che passano vicino all'asse) |
| J2 | spalla | ±95° (oltre, il link 1 tocca il piatto rotante) |
| J3 | gomito | ±95° (oltre, i condotti posteriori dei link si toccano) |
| J4 | rotazione avambraccio | 360° liberi; tenere ±120° per i cavi |
| J5 | polso | −25° … +115° |

Link 1 = 110 mm (J2→J3), link 2 = 110 mm (J3→J5). L'asse di J2 è a 122,5 mm dal tavolo.
**Imposta questi limiti nel firmware.** Con J2 oltre +90° e il braccio verso il basso, la testa tocca il tavolo.

## Come è fatta

- **Servo**: 5× Feetech STS3215 da 12 V.
  - Ogni servo sta in un alloggio con parte anteriore e coperchio posteriore removibile.
  - Il servo entra dal retro con le flange già montate.
  - 🔄 Si fissa con 4 viti autofilettanti PA 2,0 sul lato della flangia motrice e 4 sul retro, con le teste bombate nelle lamature ø4,4.
  - I connettori sono sulla faccia posteriore (lato flangia folle). Il coperchio ha una finestra per le spine.
- **J2, J3, J5 (pitch)**: forcella con due guance. Il servo sta nel link figlio.
  - I mozzi delle guance (ø20,8) girano nei fori dell'alloggio (ø21,2) e si avvitano alle flange, motrice da un lato e folle dall'altro.
  - 🔄 Le flange sono in alluminio con 4 fori filettati M3 su ø14: le guance si fissano con viti M3 metriche.
  - Il momento flettente va nella plastica, non nell'albero del servo.
- **J1 (ralla in PLA, senza cuscinetti)**:
  - Il piatto rotante ø88 appoggia sul bordo superiore della caldaia e porta il peso.
  - La gonna ø63,5 centra il piatto nel foro ø64.
  - L'anello di ritenuta ø74, avvitato sotto la gonna, impedisce il ribaltamento.
  - Il servo J1 trasmette solo la coppia, con 4 perni infilati nei fori della flangia e un po' di gioco verticale (0,4 mm).
  - Un velo di grasso al PTFE o al silicone sulle superfici che strisciano aiuta.
- **J4 (roll)**: servo assiale in un tubo nel link 2, chiuso da un tappo frontale. Il polso gira nel foro del tappo e si avvita alla flangia motrice.
- **Cavi**:
  - Bus dei servo a catena: driver → J1 → J2 → J3 → J4 → J5.
  - Su ogni link c'è un condotto chiuso sul retro, ricavato nel pezzo posteriore, con uscite vicino ai giunti.
  - Le spine di J1 scendono nel plinto da un foro sotto il supporto.
  - I fili dell'anello e della lampadina seguono lo stesso percorso ed entrano nel bricco da un foro vicino al colletto.
- **Plinto**: ottagono da 150 mm. Contiene driver servo 42×33×8, ESP32-C6 Beetle, DC-DC, 2 breadboard, presa jack 12 V e uscita USB-C.
  **La lampada da sola si ribalta con il braccio steso** (0,74 N·m contro circa 0,68 N·m di stabilità): va avvitata a una base di legno.
  🔄 Si fissa con 4 viti da legno passanti da sotto la tavola (vedi **Viti**).

## Verifiche fatte (in `report_verifiche.txt`)

- Tutti i 19 pezzi sono solidi validi ed entrano nel piatto 220×220×250.
- Le flange motrici sono sull'asse dei giunti, con errore di 0,000 mm, controllato anche sugli oggetti del file salvato.
- Interferenze in 11 pose, con servo, flange e spine inclusi: **nessuna nella posa di lavoro**. Le collisioni compaiono solo oltre i limiti della tabella sopra.
- Montaggio: per ognuno dei 5 servo ho simulato l'ingresso nell'alloggio con le flange montate. Passano tutti.
- Coppie, con masse calcolate dal CAD (totale circa 870 g, servo inclusi):

| Posa | J2 | J3 | J5 |
|---|---|---|---|
| lavoro | 0,37 N·m (13% stallo) | 0,26 N·m (9%) | 0,02 N·m |
| braccio steso orizzontale | 0,74 N·m (25%) | 0,30 N·m (10%) | 0,05 N·m |

  Stallo dell'STS3215 a 12 V: circa 2,9 N·m. Non serve una molla di compensazione.

## Tolleranze

| Accoppiamento | Gioco |
|---|---|
| mozzo nel foro (J2, J3, J5, J4, testa) | 0,4 mm sul diametro |
| gonna del piatto nel bordo della caldaia | 0,5 mm sul diametro |
| gioco verticale del piatto J1 | 0,4 mm |
| servo nell'alloggio | 0,25 mm per lato |
| perni J1 nei fori della flangia | ø2,3 |
| fori di passaggio | M2 ø2,4, M2.5 ø2,8, M3 ø3,4 |
| fori pilota per autofilettanti (niente inserti) | viti da 3,0 ø2,5, viti da 2,5 ø2,1 |
| 🔄 lamature teste viti servo | ø4,4 × 2 mm (staffa J1: ø4,4 × 1,5 mm) |
| 🔄 lamature teste viti coperchi e tappo J4 | ø4,6 × 2 mm |

Se la stampante tende ad allargare o stringere i fori, correggi dallo slicer (compensazione XY dei fori) o dai parametri `bore_r` e `hub_r` dello script. Non limare a mano.

## Stampa

**Impostazioni consigliate (PLA)**
- Ugello 0,4, layer 0,2 mm. Per le guance e i mozzi va meglio 0,16 mm.
- **4 perimetri** su tutti i pezzi: le viti autofilettanti fanno presa nelle pareti.
- Riempimento 25% (gyroid). Per guance, piatto rotante, link e supporto J1 meglio 40%.
- Senza "bordo/brim", tranne che su Link1_Anteriore e Testa_Moka, che sono alti.

**Orientamento e supporti** (gli STL sono già orientati, basta caricarli)

| Pezzo | Supporti | Note |
|---|---|---|
| Base_Plinto, Base_Coperchio, Base_Caldaia, Base_SupportoJ1, J1_StaffaServo | no | linguette della caldaia smussate a 45° |
| J1_PiattoRotante, J1_AnelloRitenuta | no | la faccia su cui striscia il piatto va sul piatto della stampante: è la più liscia |
| J2_GuanciaAnteriore / Posteriore | sì, solo dal piatto | piccoli sbalzi |
| Link1_Anteriore, Link2_Anteriore | sì, oppure ponte | soffitto dell'alloggio servo largo circa 25 mm |
| Link1_Posteriore, Link2_Posteriore | sì, solo dal piatto | condotto cavi |
| Link2_TappoJ4 | no | |
| Polso_Anteriore | sì, solo dal piatto | |
| Polso_Coperchio, Testa_GuanciaPosteriore, Testa_Coperchio | no | |
| Testa_Moka | sì | fondo del bricco, stampato capovolto |

## Cosa stampare prima (test, circa 2 ore e 35 g di PLA)

1. **`Polso_Anteriore` + `Polso_Coperchio`** (circa 27 g). Su questo pezzo verifichi tutto quello che si ripete negli altri alloggi:
   - il servo entra con le flange montate, senza forzare e senza ballare;
   - 🔄 le PA 2,0 entrano nei fori del servo e fanno presa: se vanno a fondo prima di stringere, usa ×6 invece di ×8;
   - il coperchio si chiude con le autofilettanti da 2,5, senza spaccare le pareti;
   - 🔄 la flangia motrice J4 si avvita al polso con le M3×8, entrando dai fori di accesso;
   - con il coperchio chiuso le spine dei connettori entrano dalla finestra;
   - il foro del mozzo J5 (ø21,2) è tondo e liscio.
2. **Prova della ralla J1**. Nello slicer taglia la parte alta di `Base_Caldaia` (ultimi 10 mm) e il piatto rotante. Controlla che la gonna giri nel foro senza gioco eccessivo e che l'anello di ritenuta si avviti.
3. Se va tutto bene, stampa il resto. Ordine consigliato: base, J1, link 1, link 2, testa.

Se il test non va, correggi i parametri nello script, rigenera e riesporta gli STL:
- servo troppo stretto o largo → parametro di gioco in `servo_pocket()`;
- fori del mozzo → `bore_r` / `hub_r`.

## Materiali

- 5× Feetech STS3215 12 V, con flange e viti delle flange in dotazione
- Driver servo, DC-DC, ESP32-C6 Beetle, 2 breadboard, presa jack 12 V
- Anello WS2812 da 12 LED, lampadina ø15×35
- 🔄 Viti: vedi la sezione **Viti** qui sotto (anche in `lista_viti.txt`).
- Cavi dei servo:

| Tratto | Lunghezza minima |
|---|---|
| driver → J1 | 120 mm |
| J1 → J2 | 180 mm |
| J2 → J3 | 180 mm |
| J3 → J4 | 150 mm |
| J4 → J5 | 170 mm |

  Se quelli in dotazione sono da 15 cm, per J1 → J2 e J2 → J3 vanno allungati.
- Fili per anello LED e lampadina: almeno 55 cm.
- Base di legno per fissare il plinto. Grasso al PTFE per la ralla J1.

## 🔄 Viti

Lunghezza della vite = plastica sotto la testa + presa, verificata su ogni sede del modello.

**Tipi di vite**
- **Metriche M3** (ISO 4762 a brugola, o ISO 7380 a testa bassa): solo nelle flange dei servo, che sono in alluminio con fori filettati.
- **Autofilettanti per plastica**: tutte le altre. Vanno bene le viti per plastica tipo PT, le comuni autofilettanti a croce testa bombata (PA) dei kit per elettronica, o le autofilettanti per lamiera DIN 7981. Diametro 2,0, 2,5 o 3,0 (2,9 per DIN 7981). Avvitarle a mano, senza forzare: ogni foro regge 3–4 smontaggi.
- **Viti in dotazione ai servo**: M3×6 metrica al centro della flangia motrice, PA 3,0×5 al centro della flangia folle.

| Stato | Dove | Q.tà | Vite | Testa | Plastica sotto la testa + presa |
|---|---|---|---|---|---|
| 🔄 | Servo → alloggio (J2–J5: 8 ciascuno; J1: 4 nella staffa) | 36 | autofilettante PA 2,0×8 | bombata, ø ≤ 4,2 | 4,2 (davanti) / 3,6 (dietro) + foro nel servo. Profondità non indicata dal datasheet: se va a fondo, ×6 |
| 🔄 | Flange motrici: J2, J3, J4 (polso), J5 (testa) | 16 | **M3×8 metrica** | cilindrica; sul polso J4 testa bassa (≈1 mm di spazio sotto il servo J5) | 6 + 2 (piastra flangia 2,5; dietro c'è un vuoto di 2,2 mm, quindi massimo M3×10) |
| 🔄 | Flange folli: J2, J3, J5 | 12 | **M3×10 metrica** | cilindrica | 8 + 2 (piastra flangia 2,1; massimo 3,4 mm oltre la faccia, **non ×12**) |
| = | Coperchi alloggi J2, J3, J5 + tappo J4 | 16 | autofilettante 2,5×12 | cilindrica o bombata, ø ≤ 4,5 (lamatura ø4,6 × 2) | 3,4 + 8,6 (foro pilota 10) |
| = | Anello di ritenuta J1 | 3 | autofilettante 2,5×10 | bombata | 3 + 7 (foro pilota 8) |
| = | Staffa J1 → supporto | 4 | autofilettante 2,5×10 | bombata | 3 + 7 (foro pilota 10) |
| 🔄 | Guancia posteriore testa (da dentro il bricco) | 2 | autofilettante **2,5×14** | bombata | 7,6 + 6,4 (foro pilota 9) |
| 🔄 | Caldaia → plinto (da dentro il plinto) | 4 | autofilettante **3×8** | bombata | 3 + 5 (foro pilota 7) |
| 🔄 | Supporto J1 → plinto (da dentro il plinto) | 2 | autofilettante **3×8** | bombata | 3 + 5 (foro pilota 6) |
| 🔄 | Guance J2 → piatto rotante | 4 | autofilettante **3×10** | bombata | 4 + 6 (foro pilota 7) |
| 🔄 | Coperchio Link1, viti vicino a J3 | 2 | autofilettante **3×10** | bombata | 4,5 + 5,5 (foro pilota 6) |
| 🔄 | Coperchio Link1, vite in basso lato −X | 1 | autofilettante **3×8** | bombata | 2,5 + 5,5 (foro pilota 6) |
| 🔄 | Coperchio Link1, vite in basso lato +X | 0 | **non mettere** | — | cade nell'apertura del condotto cavi |
| = | Coperchio Link2 | 3 | autofilettante 3×12 | bombata | 8 + 4 (foro pilota 5) |
| 🔄 | Tavola di legno + coperchio → plinto | 4 | **vite da legno svasata ø3,0** | svasata, nella tavola | tavola + 3 + 10–15 (foro pilota nel plinto profondo 24). Con tavola da 18 mm: 3×35 |

Per forare la tavola usa `Base_Coperchio` come dima.

## 🔄 Verifica: vite centrale della flangia motrice

**Da fare su un servo prima di montare qualsiasi giunto.**

La flangia motrice si fissa all'albero con la vite centrale M3×6 in dotazione. Nel modello del servo il foro centrale sulla faccia della flangia è un semplice ø3,2, senza svasatura: la testa quindi sporge dalla faccia per circa 1,7 mm (testa svasata) o 1,8–2,4 mm (testa cilindrica o bombata).

Le parti stampate le lasciano questo spazio:

| Parte | Spazio per la testa |
|---|---|
| `J1_PiattoRotante` (mozzo sotto il piatto) | **0,5 mm, nessun incavo** |
| guance J2, J3, J5 (`J2_GuanciaAnteriore`, guancia integrata di `Link1_Anteriore`, `Testa_Moka`) e polso J4 (`Polso_Anteriore`) | incavo ø6,6 × 1,6 mm |

Se la testa non ci sta, il pezzo appoggia sulla vite invece che sulla flangia. Su J1 è peggio: il piatto non appoggia più sul bordo della caldaia e il peso del braccio finisce sull'albero del servo.

**Verifica:** monta una flangia motrice con la sua vite centrale e misura di quanto sporge la testa dalla faccia della flangia. Guarda anche se il foro centrale della flangia vera ha una svasatura a cono: in quel caso una vite svasata va a filo e non serve fare niente.

| Sporgenza | Cosa fare |
|---|---|
| ≤ 0,4 mm | niente |
| 0,4 – 1,6 mm | forare solo il piatto J1 |
| > 1,6 mm (il caso più probabile) | forare il piatto J1 **e** guance e polso |

> 💡 **Soluzione senza ristampare: un foro con il trapano.**
> - **Profondità:** sporgenza misurata + 0,5 mm, misurata sul bordo del foro (circa 3 mm con una testa bombata da 2,4 mm).
> - **Piatto J1:** foro ø7 al centro del mozzo, sotto il piatto. Il centro sta a metà tra due perni opposti: fai prima un foretto guida da 2–3 mm, poi allarga a ø7. Il mozzo è pieno e spesso circa 10 mm; tra il foro e i perni restano circa 2,3 mm di plastica.
> - **Guance e polso:** allarga l'incavo esistente con una punta ø7, usando come guida il foro passante ø3,4 al centro. Tra l'incavo e i fori delle 4 viti M3 restano circa 1,8 mm.
> - **Come:** a mano o con il trapano al minimo, a piccoli passi (ad alta velocità il PLA si scioglie). Va bene anche una svasatrice o una fresa a fondo piatto da 7–8 mm. Prova spesso con flangia e vite montate: il pezzo deve appoggiare piatto sulla flangia, senza dondolare.

La flangia folle non ha questo problema: la sua vite centrale (PA 3,0×5) entra nel foro ø6 della flangia e resta sotto la faccia.

## Montaggio

1. **Base**:
   - elettronica nel plinto;
   - 🔄 supporto J1 avvitato al plinto da dentro il plinto (2× 3×8);
   - servo J1 nel supporto, poi staffa sopra;
   - spine J1 nel plinto dal foro sotto il supporto.
2. **Ralla J1**:
   - piatto rotante nella caldaia, con i 4 perni nei fori della flangia;
   - anello di ritenuta avvitato da sotto (3× 2,5×10);
   - 🔄 poi caldaia sul plinto (4× 3×8, da dentro il plinto);
   - 🔄 coperchio del plinto: appoggialo sulla tavola di legno e fissa tutto con 4 viti da legno da sotto la tavola.
3. **Link 1**:
   - servo J2 in `Link1_Anteriore`;
   - 🔄 guancia anteriore J2 avvitata alla flangia motrice (4× M3×8), poi al piatto rotante (2× 3×10).
4. **Link 2**:
   - servo J3 in `Link2_Anteriore`;
   - 🔄 Link 2 sul mozzo della guancia integrata di Link 1, avvitato alla flangia motrice J3 (4× M3×8).
5. **Servo J4** nel tubo di Link 2, cavo nel vano sotto, poi `Link2_TappoJ4`.
6. **Polso**:
   - `Polso_Anteriore` sul mozzo del tappo;
   - 🔄 viti sulla flangia J4 (4× M3×8 a testa bassa) attraverso i fori di accesso, prima di inserire il servo J5.
7. **Servo J5** nel polso, poi `Polso_Coperchio`.
8. **Coperchi posteriori**:
   - `Link2_Posteriore`;
   - 🔄 `Link1_Posteriore` (chiude anche il condotto cavi): 3 viti, la quarta (in basso, lato +X) non va messa; flangia folle J3 con 4× M3×10;
   - 🔄 `J2_GuanciaPosteriore`, avvitata alla flangia folle J2 (4× M3×10) e al piatto (2× 3×10).
9. **Testa**:
   - 🔄 `Testa_Moka` sulla flangia motrice J5 (4× M3×8);
   - 🔄 `Testa_GuanciaPosteriore` avvitata alla flangia folle (4× M3×10) e al colletto, da dentro il bricco (2× 2,5×14);
   - anello LED e lampadina incollati;
   - `Testa_Coperchio`.

🔄 Prima di cominciare fai la **Verifica: vite centrale della flangia motrice** (sezione sopra) ed eventualmente i fori.

Cablare a ogni passo, facendo passare i cavi nei condotti prima di chiudere i coperchi. Prima di avvitare le flange, porta ogni servo al centro (posizione 2048) da software.

## Cose rimaste aperte

- L'ingombro delle spine dei connettori è stimato in circa 10 mm dalla faccia del servo: va confermato con il test del polso.
- La posizione dei connettori è ricavata dallo STEP del servo, perché non c'è un disegno quotato.
- 🔄 La profondità dei fori di fissaggio del servo non è nel datasheet: verificala con le prime viti PA 2,0×8 (vedi **Viti**).
- Massa e coppie usano un riempimento stimato: possono variare del ±15%.
