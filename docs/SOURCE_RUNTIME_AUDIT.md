# Kilde- og runtimegjennomgang 2026-11-21

Baseline: main f2b2063b5a06d7573669616e02bfe7939eea0e87. Statisk inspeksjon; ikke et live-testresultat.

| Rute | Status i kode | Verifikasjon som gjenstår |
|---|---|---|
| BRREG entities | Typed lead executor + direkte API | Live schema/feil og disabled switch i direkte API |
| BRREG roles, index, legal roles, group | Separate API/worker paths | Switch enforcement, ferskhet, rettigheter, live |
| SearXNG | Typed discovery, ikke evidence | Live engines, rate limits, null-resultat vs feil |
| Web | Typed fetch | Policy, redirects, tomt innhold, store dokumenter |
| PDF | Typed processing | OCR, korrupt PDF, provenance |
| NB | Typed media executor | Catalog/DH-lab/IIIF, item rights, null-resultat |
| Common Crawl, GLEIF, GDELT, RDAP, EU sanctions, announcements, accounts | Konfigurerte kilder; ikke egne typed lead routes | Ikke hevde automatisk dekning; avklar adapter/fixture/API-status |

Kildekonfigurasjonen alene er ikke et bevis på fungerende research. Ikke aktiver kandidater før tilgang og kontrakt er dokumentert. Bruk kun syntetiske fixtures eller offentlige virksomheter ved verifikasjon, og behold alle scope-/personvernregler.

Test: eksisterende CI kjører migrations, Ruff, mypy, pytest, Next-build og Playwright i 390 px. Denne gjennomgangen har ikke kjørt dem lokalt (nettverk/kopi utilgjengelig). Se AQ-043/044.


## Oppfølging
Switch-kontroll er også innført ved opptak av kjente lead-typer, direkte BRREG-endepunkter og inventory-refresh. PDF-behandling leser kun hash-verifisert råmateriale; manipulerte dokumenter feiler før ekstraksjon. Opprettelses-GUI beskriver hvilke moduler som ikke har komplett automatisert innhenting. Dette er ikke en live-kildeverifikasjon.


## Live source check
A reusable, bounded adapter smoke is available as `python -m scripts.source_smoke`; result counts and failure codes only. Public checks cover BRREG entities, NB Catalog, Common Crawl index, accounts years, GLEIF, GDELT and RDAP; optional local SearXNG. Endpoint reachability was independently confirmed for BRREG entity 974760673 and Common Crawl collinfo on 2026-11-21; this is not adapter/pipeline live verification. Report artifact from the separate Source Contracts workflow is the authoritative adapter result. No tests of disabled entitlements or bulk personal inventories.

## Live verifikasjon 2026-12-09 (AQ-044)

Miljø: lokal Python 3.12 med `requirements-dev.lock` + Trafilatura 2.4 (kun for
web-ekstraksjonsproben), PostgreSQL 17/pgvector og Redis 7 via Compose, SearXNG i
Compose, API og Dramatiq-worker startet lokalt. Commit `d2f25de` + denne
verifiseringen. Kun offentlige virksomheter/institusjoner er brukt; ingen
personopplysninger er samlet inn eller skrevet i loggen.

| Rute/komponent | Verifisert hvordan | Resultat | Gap/merknad |
|---|---|---|---|
| BRREG Enhetsregister, direkte API: søk, enhet, roller, juridiske roller, konsernstruktur | Live HTTP mot `923609016`/søk «Equinor» | HTTP 200 på alle; søk ga 20 treff | Ingen |
| BRREG rolle-totalbestand (`role-index/status`) | Live HTTP | 200; `available=false`, 0 rader | Indeksen er tom fordi import ikke er kjørt lokalt; ikke en adapterfeil |
| BRREG lead-executor | API+worker E2E med ekte BRREG-kall | Lead `COMPLETED`; 1 dokument, 1 evidence, 8 claims; raw-nedlasting 200/1777 bytes | Ingen |
| Regnskapsregisteret | Adapter-smoke | Passert, 15 tilgjengelige år | Kun metadata; ikke regnskapsuttrekk |
| Common Crawl | Adapter-smoke | Passert, 130 indekser | Ingen |
| GLEIF | Adapter-smoke | Passert, 1 treff | Ingen |
| RDAP | Adapter-smoke | Passert, domeneobjekt | Ingen |
| GDELT | Adapter-smoke | Feilet: HTTP 429 rate limited | Ekstern rate limit; ikke bekreftet kodefeil |
| SearXNG-adapter | Adapter-smoke mot lokal Compose-instans | Passert, 20 resultater | Krever lokal runtime |
| SearXNG discovery-executor | API+worker E2E | Lead `COMPLETED`; coverage provider `searxng`, 1-2 queries | Snippets er kun discovery |
| Web-fetch-executor | API+worker E2E mot `https://www.brreg.no/` | Lead `COMPLETED`; 1 dokument, provider `web_direct`, 0 claims (etter design) | Uten Trafilatura/Crawl4AI/Playwright (bare dev-lock) feiler ekstraksjonen og leadet blir `FAILED/source_error:FetchFailed`; originalbytes lagres likevel hash-verifisert først. Full ekstraksjonswaterfall er kun verifisert i research-imaget |
| PDF-executor | Integrasjonstester med fixtures | Passert i CI | Ikke live-verifisert lokalt: PyMuPDF/pdfplumber/Tesseract er ikke i dev-lock |
| NB Catalog-adapter | Adapter-smoke | Passert: 3 119 634 treff, 2 kandidater | Kun katalogmetadata |
| NB media-executor | Indirekte under WEB_MEDIA-pass | Catalog/contentfragments/contentsearch svarte 200 | DH-lab `/conc` svarte 500 gjentatt i snapshoten; denne PR-en legger til 120 s hard lead timeout og circuit breaker etter 3 påfølgende DH-lab-feil. Egen NB live-workflow er autoritativ og grønn på PR HEAD |
| Kilde-switch av | API startet med `brreg_entities`/`national_library_no` deaktivert i midlertidig config | HTTP 503 `Source disabled: brreg_entities` uten upstream-kall; WEB_MEDIA-passet gjorde ingen NB-kall med NB av | Config avviser deaktivert kilde uten dokumentert `reason` |
| SSE/jobbliveness | Live-strøm under ekte worker-pass | `status` → `heartbeat` (`fresh`) ×2 → `status COMPLETED` → `end` | Manglende/feil heartbeat terminaliserer aldri; reconnect og fremmed kursor er dekket av tester |
| Rapport/eksport | Live API på fullført BRREG-sak | `report.json` 200 (8 funn), `report.html` 200, `export` 200, raw 200 | Ingen |
| Mobil GUI / 390 px | CI `ui-smoke` på pushet commit | Grønn i CI | Lokal Playwright-nedlasting feilet (CDN-timeout); ikke kjørt lokalt |
| Full testsuite | `pytest -q` med ekte PostgreSQL/Redis | 687 passed, 4 skipped | 4 skips er runtime-avhengige |
| Porter | Ruff, mypy (90 filer), Next.js typecheck + produksjonsbygg | Alle grønne | Ingen |

Oppfølging i denne PR-en (verifisert på HEAD):
- `DELETE` av en sak med research `REQUESTED`/`ENQUEUED`/`RUNNING` gir `409`, ikke `204`; workerens avsluttende audit kan ikke feile på FK. Etter terminal audit kan saken slettes (AQ-058).
- WEB_MEDIA/NB-leads har `NB_LEAD_TIME_BUDGET_SECONDS=120`, hard `asyncio.timeout`, circuit breaker etter 3 påfølgende DH-lab-feil, og `concordance_skipped_count`; resterende items hoppes over med eksplisitt coverage (AQ-059).
- Aktiv sak som står stale etter hard krasj kan eksplisitt avsluttes med `POST /investigations/{id}/research/recover` når workeren er sikkert stoppet. Recovery markerer samme `job_id` `FAILED` med `error_code=operator_recovered`; den infererer aldri `COMPLETED`, killer ingen prosess og sletter ikke historikk. `DELETE`, rerun og SSE kan deretter fortsette.

Gjenstående funn:
- Minimal HTML (for eksempel example.com) gir tom ekstrahert tekst selv når HTTP er 200; web-fetch-executoren feiler da korrekt lukket i stedet for å hevde suksess.

Ikke hevdet verifisert: eksterne tilgangsstyrte kilder, full PDF/OCR-kjede i research-imaget, NIM-modellkall, full personresearch eller bulkimport.
