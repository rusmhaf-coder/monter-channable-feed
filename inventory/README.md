# Montér lokal lagerfeed

[Last ned inventory.xml.gz](https://raw.githubusercontent.com/rusmhaf-coder/monter-channable-feed/main/inventory/inventory.xml.gz) · [Kontroll per varehus](status.json)

GitHub Actions er satt opp til å kjøre daglig kl. 05.17 UTC og ved manuell start. Kontroller updated i status.json etter kjøring. En mislykket jobb beholder siste godkjente fil. Henting av alle 128 kilder kreves. Bømlo (354) ble levert tom ved første kontroll. Hvis kilden senere har levert varer, blokkeres også ny tom Bømlo-feed. Et fall over 30 % i et varehus stopper publisering.

Feedens nøkkel er store_code og id. Lokale priser, kampanjepriser, tilgjengelighet og hentemetode beholdes. Ugyldige priser stopper den enkelte raden. Alle publiserte rader har quantity. Desimaltall rundes ned i kildens lagerenhet uten omregning fra prisgrunnlag. Kontroller salgsenheten i kildesystemet. Null gir out_of_stock og 1–2 reduserer in_stock til limited_availability. Manglende eller ugyldig antall stopper publisering. link og store_name utelates på varenivå. Hentetid konstrueres ikke.

Kjør python3 fetch.py og deretter python3 merge.py i denne mappen med Python 3.11+ og curl. Bruk en ren cache ved ny kontroll. Sett valgfritt GitHub Actions-hemmeligheten MAIN_FEED til Channable-hovedfeedens URL for daglig ID- og prissammenligning. Uten den kontrolleres lokale data alene. main_checked viser om sammenligning ble gjennomført. Prisforskjeller er kontrollpunkter, og lokale tilbud kan være gyldige. issues.csv er en kjøringsrapport med sju dagers oppbevaring.

## Butikkoder

Kilde-URL og kontroll av innkommende store_code bruker Montér-koden. google_codes.py oversetter bare utgående store_code for de 39 avklarte profilene. Andre koder beholdes. Nøklene i status.json er Montér-koder. Feltet google_store_code viser hva som sendes til Google. Ukjent kildekode i tabellen eller kollisjon mellom utgående koder stopper publisering.
