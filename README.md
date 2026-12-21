# Utleie kalkulator

En norsk utleiekalkulator for bolig: kontantstrøm, gjeldsdekning, egenkapitalutvikling mot alternative
investeringer, Airbnb-scenario og detaljerte amortiserings- og resultattabeller. I tillegg inneholder
appen en egen side med regelverk og kilder for både utleiere og leietakere.

Grensesnittet følger designutkastet «Steg for steg»: en veiviser i fire steg med et levende sammendrag
til høyre.

## Skjermbilder

![Resultatet – steg 3 med levende sammendrag](design/screenshots/app-3-resultat.png)

| Bolig og lån | Leie og kostnader |
| --- | --- |
| ![Bolig og lån](design/screenshots/app-1-bolig-lan.png) | ![Leie og kostnader](design/screenshots/app-2-leie-kostnader.png) |

| Regler og kilder – utleier | Regler og kilder – leietaker |
| --- | --- |
| ![Regler og kilder for utleiere](design/screenshots/app-4-regler-utleier.png) | ![Regler og kilder for leietakere](design/screenshots/app-5-regler-leietaker.png) |

![Mobilvisning](design/screenshots/app-mobil.png)

## Kjør appen

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt      # eller: uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/streamlit run app.py
```

Åpne http://localhost:8501. Appen er på norsk og regner alt lokalt.

Dyp lenke til et steg: `?steg=1` (bolig og lån), `?steg=2` (leie og kostnader), `?steg=3` (resultatet,
standard) eller `?steg=4` (regler og kilder). Legg til `&rolle=leietaker` for å starte på leietakerkildene.

## Stegene

1. **Bolig og lån** – kjøpesum, egenkapital, lånetype (annuitet/serie), rente, løpetid og betalinger per år.
2. **Leie og kostnader** – leie, leievekst, månedlige kostnader, kostnads- og verdiøkning, indeksavkastning,
   Airbnb-modus og alternativ A i sammenligningen.
3. **Resultatet** – kontantstrøm for måned 1 med fordeling av leien, nøkkeltall (avkastning, gjeldsdekning,
   belåningsgrad), graf for egenkapital mot alternativer, årlig kontantstrøm, tolkning og en nedtrekksmeny med
   amortiseringstabell, månedstabell, årstabell og CSV-nedlasting.
4. **Regler og kilder** – regler i korte trekk fra husleieloven og kildelister for utleiere og leietakere,
   blant annet fra Huseierne (Huseiernes Landsforbund), Leieboerforeningen, Forbrukerrådet,
   Husleietvistutvalget, Husbanken, Skatteetaten og SSB.

## Filer

- `app.py` – Streamlit-appen (steg-for-steg-designet).
- `finance.py` – beregningsmotoren (uendret fra originalrepoet).
- `ressurser.py` – regelverk, kilder og tolkningstekst som brukes i appen.
- `docs/regelverk.md` – gjennomgang av regelverket med kilder.
- `design/` – de tre HTML-designutkastene fra designvalget, med skjermbilder i `design/screenshots/`.
- `tests/test_app.py` – tester av beregninger, stegnavigasjon, Airbnb, nullstilling og kildelister.

## Tester

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Testene bruker Streamlits `AppTest` og sammenligner blant annet viste tall med `finance.build_model`.

## Valgfri innlogging

Hvis `.streamlit/secrets.toml` finnes med `[credentials.usernames.*]` og `[cookie]` (samme format som i
originalappen), krever appen innlogging via `streamlit-authenticator`. Uten filen starter appen uten innlogging.
`secrets.toml` er ignorert i git.

## Merk

- Alle beløp er før skatt. Skatteregler og fradrag varierer – se kildene i appen og `docs/regelverk.md`.
- Informasjonen i appen er generell og ikke juridisk rådgivning.
