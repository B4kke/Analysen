# Worklog

Kort, append-only oversikt over fullførte milepæler. Dette er ikke en ny TODO-liste; aktive oppgaver hører hjemme i `TASK_QUEUE.md`.

## 2026-09-17
- Etablert scope-first investigation design i `INVESTIGATION_SCOPE.md`: valgfrie research-moduler, expansion policy, materialitet og relation depth.
- Etablert trigger-driven research design i `SEARCH_TRIGGERS.md`: søketriggere, query classes, source routing, verifier-retry, stop rules og coverage ledger.
- Opprettet canonical AI-agent task queue med eksplisitt `READY/IN_PROGRESS/BLOCKED/DONE/CANCELLED`-flyt og definition of done.
- Synkronisert canonical docs, README og AGENTS med scope-first/trigger-driven design; AQ-003 lukket som `DONE`.
- Hentet Codex-arbeidskopien til `/home/b4kke/projects/Analysen` uten å endre originalen og pushet overtakelsespunkt `6f18fbb` til `codex/analysen-foundation` på GitHub.
- Rettet JSON-dekoding av audit-payload i migreringstesten og tilhørende lint. Verifisert Ruff, mypy (49 kildefiler), 48 tester med PostgreSQL-integrasjon, `npm run typecheck` og `npm run build`. AQ-008 er ikke ferdig: full Compose-/worker-/nettlesersmoke gjenstår.
- Docker-bygg for API, worker, migrate og web passerte. Isolert Compose-oppstart på alternative porter stoppet før full tjenestestart fordi Docker Desktop/WSL mangler distro-mount-socketen `ubuntu-24-04.sock`. AQ-008 satt `BLOCKED`; eksisterende Codex-miljø er ikke endret.
- Løst Compose-blokkeringen med SearXNG-konfigurasjon i image og navngitt appvolum; CORS-standard følger web-porten. Dokumentert eksisterende datamigrering og Windows CLI/env-fil. Rettet uvalgte modulers visning. AQ-008 lukket etter full Compose-oppstart, gjentatt migrering, worker-oppstart, 48 tester i Compose-nettverket, Ruff/mypy/TypeScript, Docker-webbygg og to beståtte Chromium-smoker for opprettelse, detalj, reload og scope. Ingen live research eller bulkimport kjørt.
- AQ-004 lukket: regresjonssuite for scope-innsnevring (`tests/integration/test_scope_narrowing.py`) verifiserer blokkering av ventende leads utenfor scope, bevart coverage/status ved innsnevring og full rollback når audit ikke kan lagres. 50 tester passerer i Compose-nettverket; Ruff og mypy rene.
- AQ-005 lukket: deterministisk lead-admission (`services/lead_gate.py`, `services/scope_gate.py`-kontrakt) bak ny rute `POST /investigations/{id}/leads` med `LEAD_PROPOSED`-audit og rollback ved audit-svikt. Passive discovery-triggere kan aldri auto-kjøre. 12 gate-enhetstester + 5 ende-til-ende-integrasjonstester (`test_lead_proposals.py`); 67 tester grønne i Compose-nettverket. Arkitektur dokumentert i `ARCHITECTURE.md`.
- AQ-006 lukket: dynamiske rapportseksjoner (`services/report_sections.py`) og endpoint `GET /investigations/{id}/report/sections` skiller undersøkt/ufullstendig/ikke undersøkt/utilgjengelig/ikke valgt med coverage per modul. Deaktiverte moduler presenteres aldri som negative funn. 9 nye tester; 76 grønne i Compose-nettverket. Rapport-UI i web gjenstår (fase 6).
- AQ-009 lukket: hash-adressert immutable raw store (`services/raw_store.py`) + BRREG-ingest fyller `raw_storage_key`. Integrasjonstester beviser hash-identitet mellom dokumentrad og lagrede bytes samt idempotent gjenbruk. 78 tester grønne i Compose-nettverket. Kildeviewer i web gjenstår (fase 6).
- AQ-007 lukket: trigger eval-suite (`tests/test_trigger_eval.py`) fanger autoekspansjon uten scope, scope-riding på tvers av moduler, passive sanksjonstreff, målrettet contradiction, FINANCIAL_ANOMALY-materialitet, TEMPORAL_GAP-routing, budsjett-/kildestop og relasjonsløkker. 14 nye tester; 92 grønne i Compose-nettverket.
- AQ-010 delmål: per-sak eksport (`GET /investigations/{id}/export`) og auditert sletting (`DELETE /investigations/{id}`) med `INVESTIGATION_DELETED`-spor som overlever via `ON DELETE SET NULL`. 4 integrasjonstester; 96 grønne i Compose-nettverket. Auth/RBAC og backup/restore gjenstår.
- AQ-010 lukket: auth eksplisitt avvist per ADR-017 (lokalt nett, ingen auth). Backup/restore-runbook i `DEPLOYMENT.md` med verifisert roundtrip (identiske tellinger etter scratch-restore).
- AQ-011 lukket: NIM-planner live-verifisert. Første modellsvar var skjemainvalid og ble avvist før lagring; skjerpet prompt ga 3 gyldige forslag der gaten slapp 1 gjennom og nektet 2 med presise årsaker. Disponering av relasjonsforslag uten verifisert relasjon er korrekt fail-closed; scheduler med trigger-evaluator er neste steg.
- AQ-012 lukket: deterministisk trigger-evaluator og frontier-velger. Uverifiserte relasjoner/passive triggere blir CONTEXT_ONLY, contradiction gir målrettet verifikasjon, stopp er eksplisitte. 13 tester; 118 grønne i Compose-nettverket.
- AQ-013 lukket: lead-eksekutor for BRREG-måloppslag med re-gating ved verktøygrensen, COMPLETED/BLOCKED/FAILED-terminaltilstander, coverage-økning og audit. 6 integrasjonstester; 125 grønne totalt.
- AQ-014 lukket: opt-in LAN-binding for mobil på samme nett (default loopback), RFC1918-CORS, verifisert separat stack + bundel-URL. Postgres/Redis/SearXNG forblir loopback.
- AQ-015 lukket: worker-basert research-loop med avgrensede passer, separat commit per lead og auditert sammendrag. Evaluator-nekt parkerer som BLOCKED. 6 integrasjonstester; 131 grønne totalt.
- AQ-016 lukket: dekningsrapport-UI i web med fem seksjoner, coverage og stoppårsaker; smoke dekker rapportflyten. Native standalone-server krever `.next/static` ved siden av serveren (som i Dockerfile); feilsøkt og dokumentert implisitt via verifisert oppsett.
- Mangelrunde: API.md oppdatert med alle nye ruter (leads/eksekvering/research/eksport/rapport), README-status synkronisert, `plan_probe.py` kjører uten PYTHONPATH.
- AQ-017 lukket: research-startknapp i UI med smoke-dekning; avdekket og dokumentert at native servere må restartes etter kodeendringer.
- AQ-020 lukket: Claims/Evidence/Provenance pipeline med deterministiske modeller, repository, database migration. Content-addressed evidence, claim-evidence linking, entity resolution kandidater med negative signals. 149 tester grønne i Compose.
- AQ-021 lukket: SearXNG discovery adapter, URL canonicalisering/dedup, document fetcher med fallback chain (Trafilatura → Crawl4AI → Playwright). SSRF/egress guard, URL canonicalisering/dedup. 149 tester grønne i Compose.
- AQ-022 lukket: entity resolution med negative signaler (fødselsår-konflikt, geografisk mismatch-penalty, strukturell name-only-cap), kandidat-persistens og manuell review med guardede overganger + audit. 11 scoring-tester + 7 review-tester; 188 grønne totalt. Subagenter: mypy-fiks, 20 URL-tester, SSRF-review (9 funn, redirect-revalidering gjenstår), docs-review (fant `_store_raw`-bug + kø-feil, begge rettet), frontier depth-fiks.

- OpenCode2-orchestrering lagt inn: `analysen-orchestrator` som default primary, sju spesialiserte subagents, ni prosjekt-skills og delegert recovery-plan. AQ-020/AQ-021 reåpnet etter kodeaudit; AQ-023–AQ-028 opprettet for planner-loop, source routing, UI-kontrakter, verifier, full rapport og E2E-MVP.
- Sync-merge 2026-09-19: OpenCode2-gren fusjonert uten tap (agenter/skills/recovery-plan inn, egen kode beholdt). AQ-020 IN_PROGRESS (skjema-reparasjon 0004 + roundtrip-test), AQ-021 IN_PROGRESS (redirect-herding), AQ-022 forblir DONE.

## 2026-09-18 — Codex reparasjon av grunnmur
- AQ-020 lukket etter reparert 0004-migrering, canonical claims/evidence/relationships, immutable dokumentprovenance og PostgreSQL-regresjoner for legacy, feil evidenskobling og alias-duplikater. Luna-review gjennomført; multi-subject fingerprint ført separat som AQ-030.
- AQ-029 lukket: readiness følger pakket Alembic-head; eldre/ukjent revisjon feiler lukket og gjeldende head passerer mot isolert PostgreSQL. Samlet suite på dette tidspunktet: 247 pass, ingen skip, med isolert PostgreSQL/Redis. AQ-021 image/ekte extractor/browser/ingest-kontroll gjenstår.
- Siste Luna-review utvidet AQ-020-reparasjonen: BRREG bruker nå samme immutable dokument-upsert; PostgreSQL-regresjon sammenligner URL/tid/kilde/raw-nøkkel før og etter repeat med alternativ kilde-URL. PARTIALLY_SUPPORTED krever supports; legacy PARTIAL/context er bare kontekst for uverifiserte claims. Berørte PostgreSQL-kontrakter og ny raw-regresjon passerer.
- AQ-021 lukket etter komplett research-image og Luna-verifikasjon av fem ekte extractor/browser-fixtures med nettverk frakoblet (5 pass, 0 skip), norsk Tesseract og Java/PDF-importer. Web-ingest bevarer fetcherens typed hentetid/rawbytes og validerer kildekonfigurasjon før SQL; ekte PostgreSQL roundtrip og 11 negative ingest-kontrakter passerer.
- AQ-025 lukket: korrelert auditbasert pass-state, konsistent detalj-GET, faktiske modul-/lead-/entity-/claim-/evidensdata, sikre råkildevedlegg og reparert skjema. Luna-implementasjon/testarbeid og uavhengig integration-review gjennomført. 281 tester uten skip i full research-runtime med isolert PostgreSQL/Redis; Ruff/mypy/TypeScript/produksjonsbygg og Chromium-smoke ved 390 px passerer, inkludert råkildehash, stale/recovery, faktisk worker-fullføring og fem sekunders GET-latens uten reload. Bare testmiljøet er startet/endret; eksisterende prosjektstack og data er beholdt.
- AQ-023 lukket: planner integrert i research-loop (tom frontier → ett planner-kall → gate → fortsatt loop). Rerun dupliserer ikke terminalt arbeid; invalid output stopper deterministisk. 4 nye tester; 291 grønne totalt. Fikset API-kontraktsdrift (`planned` falt ut av ResearchPassSummary ved lesing).
- AQ-019 lukket: finansielle nøkkeltall som claims via deterministisk mapping (subagent-leveranse, verifisert av orchestrator). 6 tester.
- AQ-030 lukket: subject-scoped claim-fingerprint + migrering 0005 med lenkebevaring. 0004-tester pint til 0004; readiness krever migrert sjekk-DB. 297 grønne totalt.
- AQ-024 lukket: typed source-router + 3 nye executors (SearXNG-discovery, web-fetch, PDF-prosessering) levert av 3 subagents parallelt, dispatch + tools-bundle + integrasjon av orchestrator. 27 nye tester; 324 grønne totalt.
- AQ-026 lukket: deterministisk verifier med citation-gate, contradiction-par og verifier-triggered leads gjennom gaten (subagent-leveranse + orchestrator-ruter). Sannferdig PARTIAL/context-kontrakt i stedet for workaround. 45 verifier-tester; 369 grønne totalt.
- AQ-027 lukket: full rapportpipeline (JSON-builder + HTML/PDF fra samme kontrakt) levert av 2 subagents, integrert av orchestrator. Ruter report.json/.html/.pdf. Fikset CI-brekk (mypy i pdf_extraction) og lock-synk (research-lock manglet fpdf2). 404 grønne totalt.
- AQ-028 lukket: E2E MVP-suite (company + person/identity) mot ekte PostgreSQL, fakes kun på nettverk/modell-grensen, rerun-idempotent. 406 grønne totalt. MVP komplett: alle AQ-001–030 DONE.

- AQ-031 forberedt: canonical Nasjonalbiblioteket-kontrakt i `docs/NATIONAL_LIBRARY.md`, egen `nb-media`-subagent og `analysen-nb-media` skill lagt inn. Arkitekturvalget om item-level mixed-rights/direct-source er ført som ADR-021. Ingen NB-runtimekode er implementert ennå.
- AQ-031 lukket: deterministisk NB-seed (target + aliaser, `DIRECT_SOURCE_LOOKUP`), Catalog/IIIF/DH-lab raw-før-parse, locator-only fragments, xywh-anker + evidence-locator på crop-path, fail-closed item-rights, permitted page→crop→nor-OCR→Document/Evidence, UNRESOLVED same-name, media_mentions i JSON/HTML/PDF/web. Migrering 0008 (`UNIQUE NULLS NOT DISTINCT`) fikser NULL-rerun; rogue `entity_aliases`-indeks (utenfor migreringer, brøt legacy-duplikatdesign) slettet; stale head-pins oppdatert. 544+ tester grønne, porter rene, 390 px smoke bestått. Oppfølging: AQ-032–AQ-036.
- AQ-032 lukket: `media_mentions.evidence_id` (migrering 0009) lenker permitted crop-mentions til lagret Evidence; `MediaMention.citations` (claim_id=None, aldri fabrikkert) rendres klikkbart i JSON/HTML/PDF/web, tom liste uten evidens. 555 tester grønne, porter rene, webbygg grønt. Oppfølging: AQ-037 (eksport dekker mentions).
- AQ-033 lukket: `media_mentions.xywh_anchors` (migrering 0010, JSONB) + `match_page_anchors` (eksakt URN, canvas-fallback) — fikser at canvas-URL-ankre aldri matchet URN-lokatorer; no-crop mentions bærer typed anker + parent page-URN, crop-path beholder full geometri i Evidence-locator, rerun idempotent. 570 tester grønne, porter rene, webbygg grønt.
- AQ-034 lukket: coverage-ledger bærer query-klasser, endepunkter, kandidat/lokalisert/konkordanse/fulltekst/begrenset/hentet-tellere og tidsrom — fra executor-bump (`bump_module_coverage` med counters/endpoints/datoer, ukjente nøkler ignoreres) via `Coverage`/`CoverageEntry` til report.json og Next.js (rapport- + detaljside). NB-executor rapporterer ENTITY_ALIAS_EXACT, nb_catalog/contentfragments/contentsearch/dhlab og reelle tellinger. Egen bump-merge-test + lead-fly-asserter; full suite grønn via gate-subagent.
- AQ-035 lukket: typed `original_url` + gated NB→web_document_fetch-bro (dedup, cap 5, `DIRECT_SOURCE_LOOKUP`/WEB_MEDIA/dybde 0); kjeden til `web_fetch COMPLETED` bevist, `BLOCKED/module_disabled` uten WEB_MEDIA. 581 tester grønne via uavhengig gate-subagent.
- AQ-036 lukket: rapportsiden rendrer funn/spor/kontekst fra full report-kontrakt (subagent-leveranse, orchestrator-verifisert med build + live 390 px smoke med nye media/seksjons-asserter).
- AQ-037 lukket: per-sak eksport inkluderer medienevnter med evidensreferanser; 6 lifecycle-tester grønne.
- AQ-038 lukket (brukerønske): FORLØP-stegbar på detaljsiden (steg + lead-teller + meter, live via polling) og 30 s timeout på opprettelse; smoke med FORLØP-asserter bestått, typecheck/bygg grønt.
- AQ-039 lukket (rotårsak for brukerens feilende søk): NB Catalog leverer nå hits gruppert under `_embedded.mediaTypeResults` med nested `accessInfo`/`metadata`/compact-datoer — parseren forsto bare den gamle flate formen, så alle live-søk ga 0 kandidater (og tidligere også FAILED-leads fra worker-wiring-buggen). Parser støtter begge former, live-shape-fixture + tester lagt, fullskala live-E2E verifiserer 20 kandidater → 20 mentions-forsøk → 1 lagret mention-rad, 0 failed. Testsaker ryddet.
- Drift 2026-09-19: NB-leads feilet i worker med `source_error:AttributeError` fordi workeren sendte rå `NationalLibraryClient` der adapter-protokollen forventes (API-ruten var korrekt). Fikset wiring + fail-closed capability-guard + mypy-protokolltype (ADR-022) + regresjonstest; verifisert ende-til-ende (personsak → NB COMPLETED, 0 failed). Formål er nå valgfritt ved opprettelse (API-default `""`, web-skjemakrav fjernet) med regresjonstest.
- AQ-040 lukket: lovlig embeddable NB-artikkelcrops rendres nå faktisk i Next.js/report.html og bygges inn i report.pdf. Ny case-gatet bilderute krever samme investigation, `image_embeddable=true` og evidence→samme document før hash-verifiserte raw-bytes kan serveres; annen sak, manglende provenance eller deaktivert embed-policy gir 404. CI run #248 grønn: Alembic, Ruff, mypy (85 kildefiler), Next.js build, 596 passed / 5 skipped.

- AQ-041 lukket: UI-flyten er gjort eksplisitt fra «opprett og start» til kø → worker → resultat. REQUESTED/ENQUEUED/RUNNING skilles sannferdig, module-navn/status er menneskelige, fasefremdrift erstatter misvisende totalprosent, og autostart-feil åpner fortsatt den opprettede saken med varsel. Ny permanent Chromium-smoke i CI kjører API + Dramatiq + Next mot isolert PostgreSQL/Redis ved 390×844; CI #271 grønn med 596 pass / 5 skip. AQ-042 opprettet for ekte worker-heartbeat/SSE.

## 2026-12-09
- AQ-042 lukket: `GET /investigations/{id}/events` er en avgrenset SSE-strøm med kun offentlig checkpoint-data (status, jobb-ID, fasetidspunkter, heartbeat-ferskhet). Ingen historikkavspilling; fremmed `Last-Event-ID` ignoreres; terminaltilstand kommer utelukkende fra lagret audit-status, aldri fra manglende heartbeat, Redis-feil eller reconnect. Web viser live-strøm-status og beholder polling som autoritativ sluttstatus. 15 nye tester inkl. ekte Redis-roundtrip og kryss-jobb-isolasjon; full suite 684 passed / 5 skipped, Ruff/mypy/Next.js typecheck og bygg grønne.
- AQ-043/045/046 lukket: OpenCode V2 agent-/skill-lasting bekreftet lokalt (`opencode debug agents` + avgrenset run som lastet prosjekt-skillen); kilde-switch, lead-opptak, manipulert PDF, DELETE-CORS, web-originalbytes og discovery-dekning er dekket av grønne regresjonstester. Ingen nye personkilder eller policyutvidelser.
- AQ-059 lukket: NB-leads er nå avgrenset av 120 s wall-clock-budsjett (`stop_reason=time_budget_reached`), circuit breaker etter 3 påfølgende DH-lab-feil, og eksisterende item-cap. Skippede DH-lab-forsøk rapporteres som `concordance_skipped_count` gjennom coverage → report.json → web og i audit. To nye PostgreSQL-integrasjonstester (3 kall/5 skipped; tidsbudsjett) + 14 NB-pipeline-tester grønne; full suite 692 passed / 4 skipped.
- AQ-058 lukket: `DELETE` av en sak med research REQUESTED/ENQUEUED/RUNNING gir nå 409 under samme radlås i stedet for å slette saken under workeren; workerens terminale audit kan dermed ikke lenger feile på fremmednøkkel og brenne retries. 3 nye regresjonstester (requested/enqueued/running) + 204 etter terminal audit; 9 lifecycle-tester grønne.
- AQ-044 lukket: full live kilde-/funksjonsmatrise i `SOURCE_RUNTIME_AUDIT.md`. BRREG-direkterutene, Regnskapsregisteret, Common Crawl, GLEIF, RDAP, NB Catalog og SearXNG passerte; GDELT er ekstern 429. API+worker E2E med ekte PostgreSQL/Redis og live BRREG ga dokument/evidence/claims/råkilde, SSE vise status→fresh heartbeat→terminal, og rapport/eksport/rånedlasting svarte 200. SearXNG-discovery og web-fetch-executor fullførte live; PDF og full web-ekstraksjonswaterfall er dokumentert som ikke live-verifisert i dev-miljøet. Kilde-switch av ga 503 før upstream. 687 passed / 4 skipped, Ruff/mypy/Next-bygg grønne, CI ui-smoke grønn. Nye funn: AQ-058 (DELETE under aktivt pass) og AQ-059 (NB-tidsbudsjett).


- 2026-11-21 — AQ-043: V2-dokumentasjon, source-switch ved lead execution, intel-first detaljside og regresjonstester. CI/lokal runtime og live-kildekontroll gjenstår; ikke markert DONE.

- 2026-11-21 — AQ-043 oppfølging: CI på d1c19de ga 598 passed/5 skipped og grønn web-build; 390px smoke feilet kun på case-sensitive tekstassertion (CSS uppercase). Rettet assertion, innført kildegate på flere innganger, hash-verifisert PDF og realistisk scope-merking. Ny CI kreves.

- 2026-11-21 — AQ-042 del-leveranse: faktisk Redis worker-heartbeat, separat fra fase-/sluttstatus, saks- og jobbkorrelasjon, GUI-varsel for manglende/foreldet signal, regresjonstester. SSE og integrert live-test gjenstår.

- 2026-11-21 — AQ-046: web provenance og discovery-coverage reparert; fixtures bruker ekte immutable råsnapshot. CI gjenstår.

- 2026-11-21 — AQ-047 implementert: NB lokal crop v2, eksakt romlig tekstvalidering, OCR-timeout og pikselbudsjett, rettighetsgate for rådownload. Tidligere CI på 4830471 var grønn; NB Catalog live bestod (2 kandidater, 2,0 s); samlet source-smoke feilet pga. GDELT 429. Ny CI gjenstår.

- 2026-11-21 — NB native OCR smoke, crop-specific contrast/PSM, OCR metrics, rights-aware probe and user-friendly image preview with fallback. Native and fixture CI pending.

- 2026-11-21 — Native OCR passed on 9291d36 (synthetic 1.8 MP page, 110260 crop pixels, 6 OCR words, mean OCR confidence 90.17). Fixture Python on 28fd6ca: 625 passed / 5 skipped. Added dedicated bounded NB live document contract checks, hardened raw-download by document classification and aligned API-driven raw sink with worker-driven path. Final CI pending.

- 2026-12-01 — Fortsettelse AQ-048: analyserte CI-feil: NB live Catalog + IIIF OK, contentfragments HTTP 400 pga. feil query-parameterne `query/maxPages` istedenfor `q/fragments`. Korrigert adapter, streng mock-kildekontrakt og konservativ URN-sideindeks. Ny CI/live-kjøring kreves.

- 2026-12-01 — AQ-050: la til deterministisk OCR-basert linje-/kolonnelokal utvidelse med strenge gap og områdegrenser, samt regresjoner på tospaltet syntetisk side. Ny CI under verifisering.

- 2026-12-01 — Live NB-diagnostikk avdekket ny IIIF canvas-URL `/catalog/v1/iiif/<32hex>/canvas/<URN:NBN:pageid>`. Implementerte eksakt parvis sammenkobling, negative sikkerhetstester mot falske koblinger og bevart eldre format som eksplisitt fallback. Live-akseptanse gjenstår.

- 2026-12-01 — Live NB IIIF item+URN korrelasjon bestod begge offentlige historiske testutgaver. Resolver returnerte HTTP 400 for /full/max; byttet til dokumentert IIIF 2.x /full/full og la til URL-regresjonstest. Avventer live verifikasjon av bildet og eventuelle OCR-budsjettgrenser.

- 2026-12-01 — NB full-resolution IIIF fungerer syntaktisk, men bildet bryter 32 MiB-grensen i live-kontrakten. La inn manifest-shape-probe og eksakt heltallsbasert canvas→bilde-reprojeksjon i ren, testbar kode. Ingen ukontrollert størrelse-økning eller gjetning på transform.

- 2026-12-01 — Live NB manifest bekreftet originaldimensjoner (5841×8337 og 4935×7110) knyttet til eksakt katalog-ID og side-URN. Rettet CI lint for geometry-smoke og robuste manifest-collection-typer. Dette bekrefter IKKE at nedskalert bilde/crop fungerer ennå.

- 2026-12-01 — AQ-054: implementert skalert IIIF-fallback ved image_too_large, streng manifest-binding/aspect-ratio, kildetro koordinat-reprojeksjon, separat rettighetsgate og eksplisitt avledet raster-provenance. Full integrert CI og live bilde-OCR ikke verifisert ennå.

- 2026-12-01 — AQ-054 live-kontrakten prøver nå skalert raster bare etter eksplisitt image_too_large; rapporterer original/transformert ankerantall og status, og sammenligner aldri 1800 px med original full-resolution-kilde uten manifesttransform. Kildekontrakttester med MockTransport dekker positiv skalert respons og avvist fremmed canvas.

- 2026-12-01 — CI QA: korrigert Ruff-isort på geometry tests, import av NBMediaClientAdapter i skalert-mock, negative kodekontrakttester. Oppdaterte kliniske testkrav uten å hevde live-bilde verifisert.

- 2026-12-01 — La til scaled image negative/positive regressjoner: kildeanker vs rasteranker og canvas-data i belegg, rettighetsnekt før nettverk, avvikende resized aspect ratio.

- 2026-12-01 — La til manifest-bundet native ROI i NB adapter og begrenset live-test: 1600×1600 kildepiksler, nøyaktig xywh offset, streng responsdimensjon, sekundær scaled fallback. Ingen original helside beholdes. Live akseptanse av ROI avventes.

- 2026-12-01 — AQ-055 lagt til både ren geometri/coordinate translation test og MockTransport-tests for native IIIF ROI med 1600×1600 raster. Avvisning av ikke-matchende manifest stopper alle image-GET-kall.

- 2026-12-01 — Rettet vesentlig funn: original raster overstiger 45 MP selv når komprimerte byte passer under 32 MiB; derfor traff ikke opprinnelig fallback. Integrerte byte-/pixel-budget fallback: native ROI først, skalering deretter, aldri uten manifest og rettighetskontroll. Live-verifikasjon kreves.

- 2026-12-01 — Negative/positive tests for native IIIF region provenance: preserve original source xywh, exact raster-local xywh, original canvas, ROI origin; denial blocks network.

- 2026-12-01 — Styrket NB-evidens: eksplisitt `source_crop` i originale canvas-piksler for native ROI, kontrollert kildegeometri og regresjon for ugyldige offset-/crop-data. Originalankere beholdes urørt; skalert raster får ikke falsk eksakt originalutsnitt.

- 2026-12-01 — Integrasjonstest på ekte isolert PostgreSQL for native IIIF ROI: originalanker, rasteranker, original canvas, ROI-offset og absolutt source_crop sammenlignes mellom Document/Evidence og strukturerte bevisverdier.

- 2026-12-01 — ReportDocument / Next.js: eksakte originalcanvas-koordinater og OCR-diagnostikk fra NB evidence locator til mediekort, typesikre valgfrie felt, streng inputvalidering og ingen data fra ikke-NB belegg. PostgreSQL- og unit-regresjoner.
