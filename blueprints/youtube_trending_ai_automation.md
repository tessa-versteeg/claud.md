# Blueprint: Wekelijkse trending AI-automation video's naar dashboard

## Doel

Elke week de best presterende (meeste views) YouTube-video's binnen de "AI automation" niche verzamelen en in een Google Sheets dashboard zetten, zodat trends en content-inspiratie snel zichtbaar zijn.

## Benodigde input

- `YOUTUBE_API_KEY` — YouTube Data API v3 sleutel (`.env`)
- `GOOGLE_SHEET_ID` — ID van het Google Sheet dat als dashboard dient (`.env`)
- `GOOGLE_SERVICE_ACCOUNT_FILE` — pad naar service-account JSON met edit-toegang tot het sheet (`.env`)
- Zoekwoorden voor de niche (standaard hieronder, aan te passen via `--keywords`)

## Welke systems gebruikt moeten worden

1. `systems/fetch_youtube_trending.py`
   - Doorzoekt YouTube op de keywords: `"AI automation"`, `"AI agent workflow"`, `"n8n automation"`, `"Zapier AI"`, `"AI workflow automation"`
   - Filtert op video's gepubliceerd in de afgelopen 7 dagen (`--days` aanpasbaar)
   - Haalt viewcounts op via de `videos.list` endpoint
   - Dedupliceert video's die via meerdere keywords worden gevonden (op video-ID)
   - Sorteert op views (hoog naar laag), behoudt top-N (standaard 25, `--top` aanpasbaar)
   - Schrijft resultaat naar `data/trending_videos_<YYYY-Www>.csv` (lokale intermediate)

   Run: `python systems/fetch_youtube_trending.py`

2. `systems/update_sheets_dashboard.py`
   - Leest de CSV van stap 1
   - Schrijft naar tabblad `Dashboard` in het Google Sheet (`GOOGLE_SHEET_ID`)
   - Kolommen: Rank, Titel, Kanaal, Views, Gepubliceerd op, URL
   - Overschrijft het tabblad volledig bij elke run (dashboard toont altijd alleen de actuele week)

   Run: `python systems/update_sheets_dashboard.py data/trending_videos_<YYYY-Www>.csv`

## Verwachte output

Een bijgewerkt Google Sheet, tabblad "Dashboard", met de top-25 trending AI-automation video's van de afgelopen 7 dagen, gesorteerd op views. Plus een lokale CSV-kopie in `data/` als audit-trail.

## Hoe edge cases worden afgehandeld

- **Geen nieuwe video's gevonden**: script stopt zonder het sheet te overschrijven (vorige week se data blijft staan), logt een duidelijke melding
- **YouTube API quota overschreden**: script stopt met foutmelding; dit is een betaalde/quota-gebonden API → altijd eerst toestemming vragen aan de gebruiker voordat opnieuw geprobeerd wordt
- **Duplicate video's over keywords heen**: gededupliceerd op video-ID vóór het ophalen van statistics
- **Tabblad "Dashboard" bestaat nog niet**: wordt automatisch aangemaakt
- **Service-account heeft geen toegang tot het sheet**: gspread gooit een 403-fout; controleer of het sheet gedeeld is met het service-account e-mailadres (zie setup hieronder)

## Eenmalige setup (door gebruiker)

1. **YouTube Data API key**: aanmaken via Google Cloud Console → API's & Services → Credentials. Zet in `.env` als `YOUTUBE_API_KEY`.
2. **Google service account**: aanmaken in hetzelfde (of een nieuw) Google Cloud project, Google Sheets API inschakelen, JSON-sleutel downloaden, opslaan als bestand (pad in `.env` als `GOOGLE_SERVICE_ACCOUNT_FILE`).
3. **Google Sheet delen**: maak een Google Sheet aan, deel het met het e-mailadres van het service account (te vinden in de JSON, veld `client_email`) met Editor-rechten. Zet de Sheet-ID (uit de URL) in `.env` als `GOOGLE_SHEET_ID`.
4. **Dependencies installeren**: `pip install -r requirements.txt`

## Planning

Wekelijks automatisch, elke maandag 08:00 — opgezet via een scheduled run zodra de credentials hierboven zijn ingevuld en een eerste handmatige run succesvol is.

## Geleerde lessen / wijzigingen

_(wordt aangevuld zodra het system in productie draait en er rate limits, timing-eigenaardigheden of ander onverwacht gedrag wordt ontdekt)_
