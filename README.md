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
  - Si fissa con 4 viti M2 sul lato della flangia motrice (teste svasate a filo) e 4 sul retro.
  - I connettori sono sulla faccia posteriore (lato flangia folle). Il coperchio ha una finestra per le spine.
- **J2, J3, J5 (pitch)**: forcella con due guance. Il servo sta nel link figlio.
  - I mozzi delle guance (ø20,8) girano nei fori dell'alloggio (ø21,2) e si avvitano alle flange, motrice da un lato e folle dall'altro.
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
| fori pilota per autofilettanti (niente inserti) | M3 ø2,5, M2.5 ø2,1 |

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
   - le M2 entrano nei fori del servo e fanno presa;
   - il coperchio si chiude con le M2.5 autofilettanti, senza spaccare le pareti;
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
- Viti (dettagli in `lista_viti.txt`):
  - 36× M2×8;
  - 28× M3×8 per le flange: **verifica che non entrino più di 3 mm nella flangia**, altrimenti toccano il servo;
  - 25× M2.5 autofilettanti (16 da 12 mm, 9 da 10 mm);
  - 21× M3×12 autofilettanti.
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

## Montaggio

1. **Base**:
   - elettronica nel plinto;
   - supporto J1 avvitato al plinto da sotto;
   - servo J1 nel supporto, poi staffa sopra;
   - spine J1 nel plinto dal foro sotto il supporto.
2. **Ralla J1**:
   - piatto rotante nella caldaia, con i 4 perni nei fori della flangia;
   - anello di ritenuta avvitato da sotto (3× M2.5);
   - poi caldaia sul plinto (4× M3 da sotto);
   - coperchio del plinto.
3. **Link 1**:
   - servo J2 in `Link1_Anteriore`;
   - guancia anteriore J2 avvitata alla flangia motrice, poi al piatto rotante.
4. **Link 2**:
   - servo J3 in `Link2_Anteriore`;
   - Link 2 sul mozzo della guancia integrata di Link 1, avvitato alla flangia motrice J3.
5. **Servo J4** nel tubo di Link 2, cavo nel vano sotto, poi `Link2_TappoJ4`.
6. **Polso**:
   - `Polso_Anteriore` sul mozzo del tappo;
   - viti sulla flangia J4 attraverso i fori di accesso, prima di inserire il servo J5.
7. **Servo J5** nel polso, poi `Polso_Coperchio`.
8. **Coperchi posteriori**:
   - `Link2_Posteriore`;
   - `Link1_Posteriore` (chiude anche il condotto cavi);
   - `J2_GuanciaPosteriore`, avvitata alla flangia folle J2 e al piatto.
9. **Testa**:
   - `Testa_Moka` sulla flangia motrice J5;
   - `Testa_GuanciaPosteriore` avvitata alla flangia folle e al colletto, da dentro il bricco;
   - anello LED e lampadina incollati;
   - `Testa_Coperchio`.

Cablare a ogni passo, facendo passare i cavi nei condotti prima di chiudere i coperchi. Prima di avvitare le flange, porta ogni servo al centro (posizione 2048) da software.

## Cose rimaste aperte

- L'ingombro delle spine dei connettori è stimato in circa 10 mm dalla faccia del servo: va confermato con il test del polso.
- La posizione dei connettori è ricavata dallo STEP del servo, perché non c'è un disegno ufficiale.
- Massa e coppie usano un riempimento stimato: possono variare del ±15%.
