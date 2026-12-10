# Task queue

Dette er prosjektets kanoniske arbeidskø for AI-agenter. Ikke opprett parallelle TODO-lister i tilfeldige dokumenter.

## Statusregler
Tillatte statuser:
- `READY`: avgrenset og klar til arbeid.
- `IN_PROGRESS`: én agent arbeider aktivt på oppgaven.
- `BLOCKED`: kan ikke fullføres uten eksplisitt avhengighet; blocker skal beskrives.
- `DONE`: acceptance criteria er oppfylt og nødvendige docs/tests er oppdatert.
- `CANCELLED`: bevisst tatt ut av scope med begrunnelse.

## Arbeidsregel
1. Velg høyest prioriterte `READY`-oppgave uten blocker.
2. Endre til `IN_PROGRESS` før større arbeid starter.
3. Fullfør hele den avgrensede oppgaven før ny oppgave startes.
4. Hvis reell blocker oppstår: sett `BLOCKED`, dokumenter nøyaktig blocker og velg deretter neste `READY`.
5. Når ferdig: verifiser acceptance criteria, oppdater relevante docs/tests, sett `DONE` og skriv én kort linje i `WORKLOG.md`.
6. Nye funn legges som nye `READY`-oppgaver; ikke gjør dem halvveis som sidearbeid.

## Definition of done
En oppgave kan bare settes `DONE` når:
- avtalt scope er implementert/dokumentert,
- ingen kjente halvferdige grener er skjult bak TODO/FIXME,
- relevante tester/valideringer er kjørt eller eksplisitt markert ikke kjørbare,
- dokumentasjon og source-of-truth er synkronisert,
- nye arkitekturvalg er ført i `DECISIONS.md`,
- eventuelle oppfølgingsoppgaver er lagt separat i køen.

## Aktiv kø

### AQ-001 — Scope-first investigation contract
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Canonical scope-modell og expansion policy dokumentert i `INVESTIGATION_SCOPE.md` og kryssreferert i arkitekturen.
**Acceptance:** Moduler, expansion policy, materialitet, relation depth og report semantics er eksplisitte.

### AQ-002 — Trigger-driven follow-up research
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Canonical trigger/query/source-routing/stop-regler dokumentert i `SEARCH_TRIGGERS.md`.
**Acceptance:** Verifier-triggered retry, coverage ledger og dataminimering i queries er definert.

### AQ-003 — Propagate scope/trigger contracts through docs
**Status:** DONE
**Prioritet:** P0
**Leveranse:** `ARCHITECTURE`, `DATA_MODEL`, `AGENT_ORCHESTRATION`, `SEARCH_CRAWLING`, `ENTITY_RESOLUTION`, `FINANCIAL_ANALYSIS`, `UI_UX`, `REPORTING`, `API`, `TESTING`, `IMPLEMENTATION_PLAN`, `README`, `DECISIONS` og `AGENTS.md` er synkronisert med canonical scope/trigger-regler.
**Acceptance:** Ingen av de oppdaterte canonical dokumentene beskriver generell auto-ekspansjon i konflikt med scope/trigger-kontraktene.

### AQ-004 — Implement investigation scope in API/schema
**Status:** DONE
**Verifisert 2026-09-17:** Typed scope-moduler, expansion policy, relasjonsdybde, modulrader med coverage og lead/search-metadata er i API og database. Scope-endringer lagres i én transaksjon med before/after-audit. Regresjonstester viser at innsnevring blokkerer ventende leads utenfor scope med `module_disabled`, bevarer coverage/status, og at en scope-endring som ikke kan auditeres rulles helt tilbake. 50 tester passerer i Compose-nettverket, inkludert denne regresjonssuiten. Planner/lead-generering gjenstår i AQ-005.
**Prioritet:** P0
**Avhenger av:** AQ-003
**Leveranse:** Typed scope modules, expansion policy, max relation depth, module-run/coverage state og lead/search metadata i API/datamodell/database.
**Acceptance:** Deaktivert modul kan ikke planlegges/kalles; scope-endringer auditeres.

### AQ-005 — Implement planner/lead scope gates
**Status:** DONE
**Verifisert 2026-09-17:** Deterministisk lead-admission ligger i `services/lead_gate.py` og håndheves i `POST /api/v1/investigations/{id}/leads`. Passive discovery-triggere kan aldri bli `PENDING`; de lagres som `BLOCKED/passive_trigger_requires_review`. Utenfor scope, uverifisert relasjon, for dyp relasjon og manglende materialitet avvises deterministisk. Hvert forslag auditlogges (`LEAD_PROPOSED`); audit-feil ruller transaksjonen tilbake. Scope-innsnevring blokkerer ventende leads i samme transaksjon som tidligere. Ende-til-ende-tester i `tests/integration/test_lead_proposals.py` viser adgang, refusjon, blokkering utenfor scope og blokkering etter innsnevring. 67 tester passerer i Compose-nettverket; nettlesersmoke består. NIM-planner kobles senere bak samme rute.
**Prioritet:** P0
**Avhenger av:** AQ-004
**Leveranse:** Planner/lead generator får scope, expansion state, information need og source capabilities; blocked actions avvises deterministisk.
**Acceptance:** Discovery alene kan ikke autorisere ekspansjon.

### AQ-006 — Coverage ledger and dynamic report/UI
**Status:** DONE
**Verifisert 2026-09-17:** Rapportseksjoner i `services/report_sections.py` skiller undersøkt, undersøkt med mangler, ikke undersøkt, utilgjengelig og ikke valgt. `stop_reason` som starter med `unavailable` gir utilgjengelig, øvrige stop-årsaker gir ufullstendig. Deaktiverte moduler lander i «Ikke valgt» og presenteres aldri som negative funn. Endpoint `GET /investigations/{id}/report/sections` serverer reelle moduldata med coverage. 7 enhetstester (`test_report_sections.py`) + 2 integrasjonstester mot reell database (`test_report_sections_api.py`); 76 tester grønne totalt i Compose-nettverket. Dynamisk dekningsrapport-UI ble deretter levert i AQ-016; full rapportgenerering gjenstår i AQ-027.
**Prioritet:** P1
**Avhenger av:** AQ-004
**Leveranse:** Per-module coverage, stop reason, not-investigated state, dynamic report sections og context-only graph state.
**Acceptance:** Rapport kan skille undersøkt, ikke undersøkt, ufullstendig og utilgjengelig.

### AQ-007 — Search-trigger eval suite
**Status:** DONE
**Verifisert 2026-09-17:** `tests/test_trigger_eval.py` fanger firma-/person-autoekspansjon uten aktivt scope (parametrised over modul/trigger), kryss-modul-«scope-riding» (WEB_MEDIA-funn kan ikke autorisere COMPANY_NETWORK), CONTEXT_ONLY-autoekspansjon, passive sanksjonsmatch som aldri auto-kjører, målrettet CONTRADICTION fremfor bred søking, FINANCIAL_ANOMALY som krever valgt modul + materialitet med dokumentert årsak, TEMPORAL_GAP kun i valgt HISTORICAL_WEB, budsjett-/kildestop og relasjonsløkke utover dybdelimit. 14 tester; 92 grønne totalt i Compose-nettverket. Eval-suite er deterministisk uten modellkall; NIM-modellens egen trigger-kvalitet evalueres separat når planneren kobles.
**Prioritet:** P1
**Avhenger av:** AQ-005
**Leveranse:** Tester for trigger selection, scope blocking, contradiction retry, no-loop og no-unnecessary-expansion.
**Acceptance:** Test-suite fanger firma-/person-autoekspansjon uten aktivt scope.

### AQ-008 — Kjørbar lokal grunnmur
**Status:** DONE
**Verifisert 2026-09-17:** Bind-mount-avhengigheten er fjernet med innebygd SearXNG-konfigurasjon og navngitt appvolum. Isolert Compose starter alle tjenester, migrering kjører også ved gjentatt oppstart, worker-prosessene starter med registrerte actors. 48 tester passerer i Compose-nettverket (inkludert PostgreSQL-integrasjon), samt Ruff, mypy, TypeScript og Docker-webbygg. Headless Chromium oppretter en syntetisk investigation, åpner og laster detaljsiden på nytt, verifiserer lagret scope og skiller uvalgte moduler fra uutførte valgte moduler. Ingen live research-/bulkimport-jobb er kjørt. Se `TESTING.md` og `DEPLOYMENT.md` for kommandoer og datamigreringshensyn.
**Prioritet:** P0
**Leveranse:** Versjonerte migreringer, validerte konfigurasjoner, fungerende Redis-worker, Compose healthchecks/oppstartsrekkefølge, låste avhengigheter, investigation-skjema i web og CI.
**Acceptance:** Ren database kan migreres; gjentatt upgrade er trygg; API gir korrekt readiness; web oppretter/leser reell investigation med scope; integrerte tester og bygg passerer. Dette er grunnmur, ikke ferdig autonom research-/rapportmotor.

### AQ-009 — Immutable raw evidence og komplett provenance
**Status:** DONE
**Verifisert 2026-09-17:** Hash-adressert raw store (`services/raw_store.py`) skriver originalrespons til `RAW_EVIDENCE_DIR` som `sha256/xx/yy/<digest>` før normalisering. Innholdet er immutable: eksisterende snapshot overskrives aldri, skriving er atomisk via temp-fil + rename. BRREG-ingest fyller nå `raw_storage_key` på dokumentraden, og nøkkelen peker på bytes som hasher til dokumentets `sha256`. Integrasjonstester (`test_raw_evidence.py`) verifiserer at lagret innhold hash-identisk er med payloaden og at gjentatt ingest av samme payload ikke lager duplikater. 78 tester grønne i Compose-nettverket; Ruff/mypy rene; nettlesersmoke består. Full kildeviewer i web og provenance for øvrige kilder er videre arbeid i fase 6.
**Prioritet:** P0
**Leveranse:** Lagre originalrespons før normalisering/LLM, hash-adressert object store, bevar hentetid per snapshot, full kildeviewer og provenance-kontrakttester.
**Acceptance:** Hvert material claim kan spores til lagret kildebelegg og originalsnapshot. BRREG-ingest fyller raw_storage_key med immutable canonical JSON; web-fetch bevarer originale HTTP-bytes.

### AQ-010 — Tilgang og retention før ekstern drift
**Status:** DONE
**Verifisert 2026-09-17:** Auth/RBAC er eksplisitt avvist per ADR-017 (lokal én-operatør-drift, loopback, fast `local-operator`-aktør). Levert i stedet: per-sak eksport (`GET /investigations/{id}/export`), auditert sletting (`DELETE /investigations/{id}` med overlevende `INVESTIGATION_DELETED`-spor) og backup/restore-runbook med verifisert roundtrip (dump → scratch-restore → identiske tellinger: 11 saker, 275 audit-rader, skjema 0002_scope). 4 integrasjonstester (`test_lifecycle.py`); 96 tester grønne totalt.
**Prioritet:** P1
**Leveranse:** Auth/RBAC, operatøridentitet, retention, export/deletion og backup/restore.
**Acceptance:** Ekstern/flerbrukerdrift har saksspesifikk tilgang og dokumentert datalivssyklus. Nåværende Compose er kun lokal énbrukerdrift.

### AQ-011 — NIM planner som forslagsgiver bak lead-gaten
**Status:** DONE
**Verifisert 2026-09-18:** Live NIM-kall mot `nvidia/nemotron-3-super-120b-a12b` med syntetisk kontekst. Første svar var skjemainvalid (`trigger_type: DIRECT_RELATION`, `priority: "high"`) og ble avvist av Pydantic-laget før lagring — deretter skjerpet `prompts/planner.md` med eksakte enum-verdier. Andre kall ga 3 skjemagyldige forslag; gaten slapp 1 gjennom (`WEAK_SOURCE_ONLY` → PENDING) og nektet 2 med presise årsaker (`MEDIA_CORROBORATION` → `passive_trigger_requires_review`, relasjonsforslag uten verifisert relasjon → `invalid_target`). Alt auditlogget (`LEAD_PROPOSED`). Testdata slettet via `DELETE` (204, deretter 404). Nøkkelen ble kun brukt som miljøvariabel og er ikke lagret i repoet.
**Prioritet:** P0
**Leveranse:** Typed planlegger-forslag (`domain/planner.py`), modell-uavhengig planlegger-tjeneste (`services/planner.py`) med Pydantic-validering, deterministisk dedup/cap, modellnavn fra `config/models.yaml`, og live-probe (`scripts/plan_probe.py`).
**Acceptance:** Skjemagyldig output når gaten; skjemainvalid output avvises før lagring; live NIM-kall verifisert mot syntetisk kontekst (se Verifisert-notat over).
**Fremdrift 2026-09-18:** Domene, tjeneste og 9 enhetstester på plass (fake provider). Dataminimering: modellen ser kun måltype/navn, scope, leads og budsjetter — aldri fødselsdata, identifikatorer eller raw evidence.

### AQ-012 — Trigger evaluator og frontier-valg
**Status:** DONE
**Verifisert 2026-09-18:** `services/trigger_evaluator.py` + `services/frontier.py` med typed beslutninger (`domain/trigger_eval.py`). Uverifiserte relasjoner og passive triggere blir `CONTEXT_ONLY`; contradiction på målet gir `VERIFICATION_LEAD`; finansanomalier krever valgt FINANCIALS + materialitet; besvarte/uttømte spørsmål og budsjett gir eksplisitte `STOP_*`. Frontier velger høyeste prioritet blant PENDING innen dybde. 13 tester (`test_trigger_decisions.py`); 118 grønne i Compose-nettverket. Eksekutor (faktisk innhenting) er neste steg.
**Prioritet:** P0
**Avhenger av:** AQ-005, AQ-011
**Leveranse:** Deterministisk trigger-evaluator (`FOLLOW_UP_LEAD`, `VERIFICATION_LEAD`, `CONTEXT_ONLY`, `BLOCKED_BY_SCOPE`, `STOP_*`) og frontier-velger som ordner PENDING-leads etter prioritet innen scope/budsjett. Ingen live innhenting — eksekutor kommer senere.
**Acceptance:** Relasjonsforslag uten verifisert relasjon blir `CONTEXT_ONLY`, aldri auto-kjøring; contradiction gir målrettet verifikasjon; løkker og budsjett stopper deterministisk.

### AQ-013 — Lead-eksekutor for valgte leads
**Status:** DONE
**Verifisert 2026-09-18:** `services/lead_executor.py` + `POST /investigations/{id}/leads/{lead_id}/execute` kjører `brreg_organization_lookup` mot eksplisitt mål: PENDING → RUNNING → COMPLETED med evidence/claims, coverage-økning og `LEAD_EXECUTED`-audit. Innsnevret scope blokkerer før fetch (`module_disabled`, fetch aldri kalt); ukjent lead-type → FAILED `unsupported_lead_type`; kildefeil → FAILED `source_error:*`; gjenkjøring henter ikke på nytt. 6 integrasjonstester (`test_lead_execution.py`); 125 grønne totalt i Compose-nettverket.
**Prioritet:** P0
**Avhenger av:** AQ-012
**Leveranse:** Eksekutor som kjører valgt frontier-lead (BRREG-måloppslag først) gjennom lead-gaten ved verktøygrensen, lagrer evidence, oppdaterer lead-status/coverage og auditerer. Støttede lead-typer eksplisitt allowlisted; alt annet avvises.
**Acceptance:** PENDING → RUNNING → COMPLETED/FAILED med coverage-oppdatering; innsnevret scope blokkerer før fetch; feil hos kilde gir FAILED med årsak, aldri stille suksess.

### AQ-014 — Mobiltilgang på samme nett via Docker
**Status:** DONE
**Verifisert 2026-09-18:** `BIND_ADDRESS` (default loopback) binder web/API på LAN ved opt-in; CORS-validering godtar kun loopback + RFC1918 (offentlige verter, wildcard og https avvises — testet). Separat LAN-stack verifisert: web 200 og API ready på LAN-IP, preflight fra LAN-opprinnelse 200, fra offentlig opprinnelse 400, og web-bundel peker på LAN-API-URL (gjenoppbygd med `--build-arg`, dokumentert at `up --build` mister ad-hoc args). Postgres/Redis/SearXNG forblir på loopback. Oppskrift + advarsel (kun klarerte nett, ingen auth) i `DEPLOYMENT.md`.
**Prioritet:** P1
**Leveranse:** Opt-in LAN-binding (`BIND_ADDRESS`), CORS for private nettadresser (RFC1918), dokumentert oppskrift for mobil på samme nett. Default forblir loopback.
**Acceptance:** Web og API svarer på maskinens LAN-IP; CORS-preflight fra LAN-opprinnelse passerer; web-bundel peker på LAN-API-URL. Kun klarerte nett — ingen auth per ADR-017.

### AQ-015 — Worker-basert research-loop
**Status:** DONE
**Verifisert 2026-09-18:** `services/research_loop.py` kjører én avgrenset pass: frontier-valg → trigger-evaluator → eksekutor, til frontier er tom, budsjett oppbrukt eller maks leads nådd. Evaluator-nekt (CONTEXT_ONLY/BLOCKED_BY_SCOPE) parkerer leadet som BLOCKED med årsak; hvert lead committes separat; passet auditerer `RESEARCH_PASS_COMPLETED`-sammendrag. Dramatiq-actor + `POST /investigations/{id}/research/run` (202, uten sideeffekter i test via patchet send). 6 integrasjonstester (`test_research_loop.py`, fake fetch — ingen live-kall); 131 grønne totalt i Compose-nettverket.
**Prioritet:** P0
**Avhenger av:** AQ-013
**Leveranse:** Dramatiq-actor + `POST /investigations/{id}/research/run` (202) som kjører én avgrenset research-pass over admitted frontier.
**Acceptance:** En pass fullfører kjedede PENDING-leads, stopper deterministisk, rører aldri BLOCKED-leads, og gjør ingen live-kall i tester.

### AQ-016 — Rapport-UI i web
**Status:** DONE
**Verifisert 2026-09-18:** Rapportside `/investigations/[id]/report` rendrer de fem seksjonene fra API-et med tellinger, coverage (søk/dokumenter/kilder) og stoppårsaker; «Ikke valgt» forklarer eksplisitt at fravær av funn ikke er negativt funn. Lenket fra detaljsiden. Nettlesersmoke dekker opprettelse → detalj → reload → rapport med seksjonsoverskrifter og modulnavn.
**Prioritet:** P1
**Avhenger av:** AQ-006
**Leveranse:** Rapportside per investigation som rendrer de fem seksjonene fra `GET /report/sections` med coverage og stop-årsaker, lenket fra detaljsiden.
**Acceptance:** Siden skiller undersøkt/ufullstendig/ikke undersøkt/utilgjengelig/ikke valgt; uvalgte moduler presenteres aldri som negative funn; nettlesersmoke dekker siden.

### AQ-017 — Research-start fra UI-et
**Status:** DONE
**Verifisert 2026-09-18:** «Start research-pass»-knapp på detaljsiden legger worker-pass på kø via `POST /research/run` og viser status. Hjemmesidens utdaterte «orkestratoren kommer senere»-tekst oppdatert. Smoke dekker kølegging. Sidespor avdekket at nativ API serverte gammel kode uten research-ruten (404 → «Not Found» i UI); dokumentert restart-krav i `DEPLOYMENT.md`.
**Prioritet:** P0
**Avhenger av:** AQ-013
**Leveranse:** Dramatiq-actor + `POST /investigations/{id}/research/run` (202) som kjører én avgrenset research-pass: frontier-valg → trigger-evaluator → eksekutor, til frontier er tom, budsjett oppbrukt eller maks leads nådd. Hvert lead committes separat; passet auditerer sammendrag.
**Acceptance:** En pass fullfører kjedede PENDING-leads, stopper deterministisk, rører aldri BLOCKED-leads, og gjør ingen live-kall i tester (fake fetch).

## Hygiene
Fullførte oppgaver beholdes her for sporbarhet inntil en senere opprydding flytter eldre historikk til changelog/release notes. En oppgave skal aldri bli stående `IN_PROGRESS` etter at leveransen er avsluttet.

### AQ-018 — PDF extraction pipeline
**Status:** DONE
**Verifisert 2026-09-18:** PDF text/layout extraction, table extraction, OCR fallback, deterministic financial ratios, year-over-year analysis, auditor notes/going-concern detection. 18 enhetstester + 6 integrasjonstester (`test_pdf_extraction.py`); 131 tester grønne i Compose-nettverket. Raw snapshots i object store bevares via hash-adressert `raw_store`.

### AQ-019 — Finansanalyse-modul
**Status:** DONE
**Verifisert 2026-09-19:** `services/financial_claims.py` mapper deterministisk ratios/YoY/revisjonsnotater/going-concern til claims (aldri negative funn ved manglende omtale) og persisterer via `claims_evidence.upsert_claim`. 6 tester; dekkes av full suite (291 grønne).
**Avhenger av:** AQ-018, AQ-020, AQ-021
**Leveranse:** Finansielle nøkkeltall (profitability, liquidity, solvency, efficiency), år-over-år analyse, regnskapsuttrekk, revisjonsmerknader, going-concern deteksjon — alt som claims med evidence.
**Acceptance:** Nøkkeltall beregnes deterministisk i kode (ingen LLM); år-over-år forandringer med null-base håndtering; revisjonsmerknader og going-concern detekteres og lagres som claims.

### AQ-020 — Claims/Evidence pipeline og provenance
**Status:** DONE
**Prioritet:** P0
**Verifisert 2026-09-18:** Fresh/legacy/gjentatt migrering og ekte PostgreSQL repository-roundtrip passerer. Canonical statuser, evidens fra riktig sak, kompatible supports/contradicts-koblinger, immutable første dokumentprovenance, alias-duplikater og evidence-baserte relationships er kontrollert med regresjonstester og uavhengig Luna-review. Samlet reparasjonssuite: 247 tester mot isolert PostgreSQL/Redis; web-fetch-kontrakt og runtime-image ferdigstilles separat i AQ-021. Multi-subject claim-fingerprint er særskilt oppfølging AQ-030.
**Agent:** `db-provenance`
**Reopened 2026-09-18 etter kodeaudit, bekreftet av orchestrator:** Baseline/0003 er inkonsistente (0001 oppretter allerede sources/documents/evidence/claims/claim_evidence/entities/aliases/relationships; 0003s `CREATE TABLE IF NOT EXISTS` er stille no-ops). Grønn suite dekket aldri det nye repoet. Reparasjonen bruker: `0004_claims_reconcile` (ALTERs + backfill, dropper duplikat-tabellen `entity_relations`), repo omskrevet mot kanonisk skjema (fingerprint, normalized_alias, relation-mapping), roundtrip-test verifisert.
**Leveranse:** Reparert Alembic-kjede og én canonical Source -> Document -> Evidence -> Claim -> ClaimEvidence-kontrakt med immutable raw provenance.
**Acceptance:** Fresh og legacy database migrerer til head; gjentatt upgrade er trygg; ekte PostgreSQL repository-roundtrip passerer; claim/evidence-status og constraints er konsistente mellom SQL/Pydantic/repository; stored raw bytes hasher til dokumentets SHA.

### AQ-021 — SearXNG discovery og dokumentfetch
**Status:** DONE
**Prioritet:** P0
**Verifisert 2026-09-18:** Bygget API/worker research-runtime med låste avhengigheter og Chromium; 5/5 ekte Trafilatura/Crawl4AI/Playwright-regresjoner passerer uten nettverk og uten skip (Luna). Java, PDF-biblioteker og norsk OCR verifisert. Lokalt web-fixture går gjennom uendret fetch-resultat til ekte PostgreSQL Document/Evidence med URL/tid/raw hash. 11 ingest-gate-tester avviser discovery-only, corrupt raw, feil metadata og kildepolicy før SQL.
**Agent:** `research-runtime`
**Reopened 2026-09-18 etter kodeaudit, delvis utbedret:** `_store_raw`-buggen (lagret URL i stedet for innhold) er fikset og testet. Fullført: per-hop revalidering, robots/rate/concurrency/request-/sidebudsjett, DNS/IP-pinnet transport, streaminggrenser og research-deps/browser i runtime-image.
**Leveranse:** Kjørbar research-runtime med SearXNG discovery, sikker fetch-waterfall, immutable raw web snapshots og eksplisitte crawl-budsjetter.
**Acceptance:** Docker worker/API-path som kjører research har nødvendige pakker/browser; local fixture integration dekker redirect/private redirect/content limit/failure; fetched content lagres og hash-verifiseres; snippets kan aldri bli evidence.

### AQ-022 — Entity resolution med negative signals
**Status:** DONE
**Verifisert 2026-09-19:** `services/entity_resolution.py` utvidet med fødselsår-konflikt som hard negative, geografisk mismatch-penalty (-0.25) og strukturell name-only-cap under PROBABLE_MATCH-terskel. `repositories/entity_resolution.py` persisterer scorer-kandidater med negative signaler; manuell review via `GET/POST .../resolution/...` tillater kun PROBABLE_MATCH → MATCH/NOT_MATCH og UNRESOLVED → NOT_MATCH (ellers 409), alt auditert. 11 scoring-enhetstester + 7 review-integrasjonstester; 188 grønne totalt i Compose. Kandidat-tabellen er ny (ingen baseline-konflikt); entities-innsetting bruker kun nullable kolonner. Fikset samtidig `_store_raw`-bug og versjonsavhengig `canonicalize_url`-oppførsel.


### AQ-023 — Planner integrert i research-loop
**Status:** DONE
**Verifisert 2026-09-19:** Tom frontier trigger én planner-kall per pass; forslag valideres (skjemainvalid → `planner_output_rejected`), duplikater av alle eksisterende leads hoppes over, resten innvilges via gaten. 4 nye integrasjonstester (plan→admit→execute, invalid-output-stopp, rerun-dedup, out-of-scope-blokk); `ResearchPassSummary` utvidet med `planned` (default 0, bakoverkompatibel). Fant og fikset kontraktsdrift: API-modellen droppet `planned` ved lesing. 291 grønne totalt i Compose.
**Avhenger av:** AQ-020
**Leveranse:** Ny/tom investigation kan gå fra stored scope til typed planner proposals, deterministisk lead admission, frontier/trigger-evaluering og checkpointed pass.
**Acceptance:** En tom frontier kan planlegge lovlige leads; schema-invalid planner-output avvises; `max_relation_depth` kommer fra investigation; budget/repeated-loop/STOP er deterministiske; restart/rerun dupliserer ikke terminalt arbeid.
**Recovery etter AQ-025:** Durable outbox for REQUESTED→publish, hard-crash/stale RUNNING, korrelert replay av job_id og terminal-jobb-dedup må være eksplisitt. Ikke gjetting av jobbliveness eller stille nullstilling av aktivitet.

### AQ-024 — Typed source router og executor-utvidelse
**Status:** DONE
**Verifisert 2026-09-19:** `services/source_router.py` ruter hver lead-type til nøyaktig én executor; `ExecutorTools`-bundle injiserer capabilities (manglende verktøy → `executor_unavailable`, aldri krasj). Nye executors: SearXNG-discovery (kun metadata, snippets aldri evidence), web-fetch (immutable raw snapshots, ingen claims), PDF-prosessering (ekstraksjon til dokumentet). 7 router-tester + 5/5/6 executor-tester + 4 dispatch-integrasjonstester; 324 grønne totalt i Compose. Levert av 3 subagents + orchestrator-dispatch, integrert verifisert samlet.
**Avhenger av:** AQ-020, AQ-021, AQ-023, AQ-030
**Leveranse:** Allowlisted source router og executors for BRREG target/roles, SearXNG discovery, web document fetch og PDF/document processing.
**Acceptance:** Lead type rutes eksplisitt til én executor; ingen arbitrary tool execution; alle fetch-paths går gjennom scope/trigger/provenance/coverage; source-feil gir eksplisitt FAILED/BLOCKED/coverage state.

### AQ-025 — UI/API-kontrakter og live investigation-state
**Status:** DONE
**Prioritet:** P0
**Verifisert 2026-09-18:** Korrelert pass-state og konsistent PostgreSQL-detaljsnapshot, faktiske leads/entities/claims/evidence og dokumenttellinger, saksgatet hash-verifisert råkildenedlasting og korrekt opprettelsesskjema. UI beholder data ved refresh-feil, forkaster gamle svar og avventer hver automatisk poll. Uavhengig integration-review godkjent. 281 tester uten skip i research-runtime med ekte PostgreSQL/Redis; Ruff, mypy (67 filer), TypeScript, produksjonsbygg og Chromium company/person/domain/report/stale/provenance-smoke ved 390 px passerer. Fem sekunders GET-latens med faktisk worker-fullføring passerer uten reload.
**Agent:** `ui-reporting`
**Avhenger av:** AQ-004
**Leveranse:** Reparer frontend request-shapes og erstatt statiske placeholder-states med reell worker/module/claim/evidence state.
**Acceptance:** `known_orgnrs`/`known_organizations` sendes som arrays; web kan opprette company/person targets med valgfrie felter; detaljsiden viser faktisk state og sier aldri "ikke startet"/"ingen funn" i strid med database; mobil smoke passerer.

### AQ-026 — Verifier, contradiction og citation gate
**Status:** DONE
**Verifisert 2026-09-19:** Deterministisk verifier (`services/verifier.py`, subagent-leveranse): citation-gate (aldri SUPPORTED uten reell evidensrad), contradiction-par på samme subject, missing-information needs. Ruter: `POST claims/{id}/verify`, `GET contradictions`, `POST claims/{id}/verification-lead` (CONTRADICTION/WEAK_SOURCE_ONLY gjennom gaten). Sannferdig relasjonskontrakt: PARTIALLY_SUPPORTED aksepterer `context`-relasjon (repo-regel oppdatert, workaround fjernet). 29 enhetstester + 16 integrasjonstester; 369 grønne totalt i Compose.
**Avhenger av:** AQ-020, AQ-023
**Leveranse:** Evidence-entailment verifier med typed status, contradiction handling og missing-information feedback som går tilbake gjennom trigger/scope gate.
**Acceptance:** Material claim uten evidence kan ikke bli supported/reviewed; invalid modelloutput failer lukket; contradiction genererer målrettet verification need; SQL/Pydantic/report-status er konsistente.

### AQ-027 — Full report pipeline
**Status:** DONE
**Verifisert 2026-09-19:** `domain/report.py` som felles kontrakt; `services/report_build.py` bygger deterministisk report-JSON fra claims+coverage (UNVERIFIED_LEAD aldri funn, context-only kun navn); `services/report_render.py` rendrer samme dokument til HTML (lang=nb, escapet, ingen JS) og PDF (fpdf2, deterministisk). Ruter `GET report.json/.html/.pdf` med 404-oppførsel. 22 builder-tester + 10 renderer-tester + endpoint-tester; fpdf2 låst i requirements.lock. Levert av 2 subagents parallelt, integrert verifisert samlet.
**Avhenger av:** AQ-019, AQ-025, AQ-026
**Leveranse:** `verified claims + coverage -> report JSON -> HTML -> PDF` med norsk standardrapport og klikkbar provenance.
**Acceptance:** Rapport skiller supported/partial/contradicted/insufficient og investigated/not-investigated; hver material finding har evidence; context-only entities fremstilles ikke som full research; HTML/PDF kommer fra samme report JSON.

### AQ-028 — End-to-end MVP proof
**Status:** DONE
**Verifisert 2026-09-19:** `tests/integration/test_e2e_mvp.py` beviser hele kjeden mot ekte PostgreSQL (fakes kun på nettverk/modell-grensen): company-case (create → planner → gate → frontier → router → fetch → raw → document → evidence → claim → verifier → coverage → report.json med citation url+sha) og person-case (negative signaler + manuell MATCH-review + 409 ved tvang), begge med rerun-idempotens. 406 grønne totalt i Compose.
**Reviewer:** `integration-reviewer`
**Avhenger av:** AQ-020, AQ-021, AQ-022, AQ-023, AQ-024, AQ-025, AQ-026
**Leveranse:** Reell vertical integration suite for minst én company-case og én person/identity-case.
**Acceptance:** `create -> planner -> gate -> frontier -> source router -> fetch -> raw -> document -> evidence -> claim -> verifier -> coverage -> report API/UI` passerer mot ekte PostgreSQL/worker-state. Bare external network/model boundary kan fakes. Rerun er idempotent.


### AQ-029 — Readiness følger pakket migreringshead
**Status:** DONE
**Prioritet:** P0
**Verifisert 2026-09-18:** Settings bruker pakket Alembic-head med eksplisitt miljøoverstyring. Unit-tester av eldre/ukjent revisjon og ekte PostgreSQL-readiness på head passerer. Ingen eksisterende brukerdata eller kjørende prosjektstack er endret.
**Leveranse:** Fjern foreldet default `0002_scope`; avled forventet schema fra pakkens Alembic-head og behold eksplisitt konfigurasjonsoverstyring.
**Acceptance:** Gjeldende head er ready, eldre/ukjent schema feiler lukket; runtime- og ekte PostgreSQL-sjekk passerer uten endringer i eksisterende prosjektdata.

### AQ-030 — Claim-dedup på tvers av subjects
**Status:** DONE
**Verifisert 2026-09-19:** Fingerprint inkluderer kanonisk subject-segment (`claims_evidence.claim_fingerprint` + BRREG-forfatter samlet); migrering 0005 recomputer eksisterende fingerprints på plass (frossen formel, IDer og evidenslenker bevart). 3 fingerprint-enhetstester, 2 subject-integrasjonstester (separate claims + idempotent re-ingest), legacy-migreringstest med lenkebevaring. 0004-testene pint til 0004 der de isolerer den migreringen. 297 grønne totalt i Compose.
**Leveranse:** Inkluder canonical subject-identitet i claim-fingerprint og migrer eksisterende fingerprints uten å miste evidenskoblinger.
**Acceptance:** To forskjellige entities med samme predicate/verdi i én investigation beholder separate claims; re-ingest av samme subject er idempotent. Multi-entity source routing skal ikke aktiveres før denne kontrakten er verifisert. Dagens executor er begrenset til ett eksplisitt BRREG-mål.


### AQ-031 — Nasjonalbiblioteket media-/avispipeline
**Status:** DONE
**Verifisert 2026-09-19:** Deterministisk `nb_newspaper_search`-seed (target + verifiserte aliaser, `DIRECT_SOURCE_LOOKUP`, uten planner-avhengighet) gjennom lead-gate, trigger-evaluator, source-router og eksekutor. Catalog/IIIF/DH-lab-responser lagres immutable før parsing; contentfragments er kun page locator; IIIF `xywh` bevares som evidence-locator og anchor på crop-path; DH-lab er alltid `PARTIAL_CONTEXT`; item-rights feiler lukket og restricted-case kaller aldri bildehenter; permitted-case går page bytes → raw → crop → norsk OCR → Document/Evidence; same-name forblir `UNRESOLVED`; `ReportDocument.media_mentions` deles av JSON/HTML/PDF/Next.js. Migrering 0008 (`UNIQUE NULLS NOT DISTINCT`) gjør rerun idempotent også for issue-level rader. 102 NB-enhetstester + 10 NB-integrasjonstester (ekte PostgreSQL) + 63 rapporttester; full suite 544+ grønne, Ruff/mypy rene, web typecheck/bygg grønt, 390 px Chromium-smoke bestått. Oppfølging er egne kø-items (AQ-032–AQ-036).
**Prioritet:** P0
**Agent:** `nb-media` + `research-orchestration` + `db-provenance` + `ui-reporting`
**Reviewer:** `integration-reviewer`
**Avhenger av:** AQ-020, AQ-021, AQ-022, AQ-024, AQ-026, AQ-027
**Canonical kontrakt:** `docs/NATIONAL_LIBRARY.md`
**Leveranse:** Direkte Nasjonalbiblioteket-integrasjon for person/media research med Catalog FULL_TEXT_SEARCH, page locator, IIIF OCR-koordinater, DH-lab concordance, item-level rights policy, permitted article OCR/crops, MediaMention persistence, entity resolution, claims/evidence/verifier og rapportering i felles JSON/HTML/PDF/web-kontrakt.
**Acceptance:**
- PERSON + `WEB_MEDIA` får deterministic, deduplisert NB exact-name seed uten å være avhengig av planner.
- `nb_newspaper_search` er allowlisted og går gjennom eksisterende lead/scope/source-router-kjede.
- Catalog/contentsearch/DH-lab-responser som brukes som evidence lagres immutable før parsing.
- `contentfragments` behandles som page locator og aldri som garantert artikkeltekst.
- IIIF `xywh` bevares som evidence locator og brukes som anchor ved tillatt page/crop extraction.
- DH-lab concordance merkes `PARTIAL_CONTEXT`; fulltekst merkes `FULL` bare når faktisk lovlig tilgjengelig og hentet.
- Item-level rights/access feiler lukket; restricted/library-only testcase kaller aldri page-image downloader.
- Permitted testcase kan gå page bytes -> raw store -> article crop -> norsk OCR -> Document/Evidence.
- Same-name treff er `UNRESOLVED` uten corroboration og kan ikke auto-merges til target.
- Nettavis/original-URL kan opprette gated `web_document_fetch` lead til eksisterende safe fetcher.
- `ReportDocument.media_mentions` brukes konsekvent av JSON, HTML, PDF og Next.js.
- Next.js rapportside bruker full report-kontrakt, ikke bare `/report/sections`, og mobile smoke ved 390 px passerer.
- E2E bruker ekte PostgreSQL/repositories/research-loop/verifier/report builder; bare ekstern NB/model-boundary kan fakes.
- Rerun er idempotent; full test/type/build/review-gate passerer før DONE.

### AQ-032 — Media-mention citations (oppfølging AQ-031)
**Status:** DONE
**Verifisert 2026-09-19:** Migrering 0009 (`media_mentions.evidence_id` FK, SET NULL) + repo-param + executor-threading (`_persist_crop_document` → 3-tuppel → `_persist_mention`): permitted crop lenker mention til sitt Evidence. `ReportCitation.claim_id` er nå valgfri (None for mentions, aldri fabrikkert claim); `MediaMention.citations` mappes i `report_build` fra lagret evidence+document-rad og rendres klikkbart i JSON/HTML/PDF/Next.js. Mentions uten evidens har tom liste i alle renderere. 3 builder-tester + 3 renderer-tester + oppdatert endpoint-kontrakt (17 felt) + repo-roundtrip med evidence_id + ny integrasjonstest (crop → evidence_id → report-citation, ekte PostgreSQL); full suite 555 grønne, Ruff/mypy rene, web typecheck/bygg grønt.
**Prioritet:** P1
**Avhenger av:** AQ-031
**Leveranse:** `citations` per media mention i `ReportDocument` (NATIONAL_LIBRARY.md report contract), persistert evidenskobling fra executor og mapping i `report_build`, rendering i HTML/PDF og typer i Next.js — uten å fabrikkere lenker der provenance mangler.
**Acceptance:** Hver media mention med lagret Document/Evidence eksponerer klikkbar citation i JSON/HTML/PDF/web; mentions uten evidens har tom citations-liste, aldri fabrikkerte lenker.

### AQ-033 — Per-mention xywh/locator-persistens (oppfølging AQ-031)
**Status:** DONE
**Verifisert 2026-09-19:** Migrering 0010 (`media_mentions.xywh_anchors` JSONB) + repo-param (tomme strenger → NULL) + executor-wiring: ny pure matcher `match_page_anchors` (eksakt URN først, canvas-fallback på item/issue + sidenummer) korrelerer IIIF-ankre til fragmentsider — tidligere matchet canvas-URL-er aldri URN-lokatorer, så verken crop-ankring eller persistens slo til på reelle NB-former. `MediaMention.xywh_anchors` mappes i `report_build` og vises som Tekstanker-linje i HTML/PDF/Next.js; rader uten ankre har tom liste. 7 matcher-tester (inkl. fixture-form-bevis) + render/builder/repo-tester + lead-fly-integrasjon (canvas-fallback → rad, ekte PostgreSQL); full suite 570 grønne, Ruff/mypy rene, web typecheck/bygg grønt.
**Prioritet:** P2
**Avhenger av:** AQ-031
**Leveranse:** Migrering med `xywh`/locator-kolonne på `media_mentions` (ordentlig ALTER, ikke IF NOT EXISTS-paper-over), repo-param, executor-wiring fra `xywh_by_page` og mapping i `build_media_mention_from_row`, slik at også mentions uten validert crop bærer typed anker.
**Acceptance:** No-crop mention bevarer IIIF-anker + parent page URN typed; crop-path fortsetter å bære full geometri i Evidence-locator; rerun forblir idempotent.

### AQ-034 — NB-dekning i coverage-ledger (oppfølging AQ-031)
**Status:** DONE
**Verifisert 2026-09-19:** `Coverage`/`CoverageEntry` bærer endpoints, query-klasser, 6 tellere og tidsrom; `bump_module_coverage` akkumulerer tellere (ukjente nøkler ignoreres), deduperer lister og utvider tidsrom monotont; NB-executor rapporterer query-klasse, endepunkter og reelle tellinger; report.json og Next.js viser forsøkt/funnet/blokkert. Egen bump-merge-test + lead-fly-asserter (ledger + report.json); full suite grønn (570 via gate-subagent, deretter 581 med AQ-035), Ruff/mypy rene, web typecheck/bygg grønt.
**Prioritet:** P2
**Avhenger av:** AQ-031
**Leveranse:** `CoverageEntry`/ledger bærer NB query classes, endpoints, kandidat-/side-/concordance-/full-/restricted-/fetch-tellinger og tidsrom (i dag kun i `LEAD_EXECUTED`-audit), med mapping fra executor-bump til `report_build`.
**Acceptance:** `WEB_MEDIA`-dekning viser hva som er forsøkt, funnet og blokkert; «ingen funn» er bare gyldig innen dokumentert dekning.

### AQ-035 — Automatisk NB til web_document_fetch-bro (oppfølging AQ-031)
**Status:** DONE
**Verifisert 2026-09-19:** Typed `original_url` (kun http(s) med hostname) fra Catalog-metadata via `parse_original_url` → `NBIssueCandidate` → executor-bro: `collect_original_urls` (dedup, cap 5) + `build_original_url_lead` (WEB_MEDIA/dybde 0/`DIRECT_SOURCE_LOOKUP`) + `bridge_original_urls` som foreslår via deterministisk `propose_lead`-gate (aldri direkte fetch), med rerun-dedup mot lagrede leads og `bridged_count/blocked` i audit. Kjeden `NB COMPLETED → PENDING web_document_fetch → web_fetch COMPLETED` er bevist mot ekte PostgreSQL (kun fetch-transport fakes); uten WEB_MEDIA blir forslaget `BLOCKED/module_disabled`. Parser/collector-enhetstester + 4 bro-integrasjonstester; full suite 581 grønne (uavhengig gate-subagent, null fikser), Ruff/mypy rene, web typecheck/bygg grønt.
**Prioritet:** P2
**Avhenger av:** AQ-031
**Leveranse:** Deterministisk bro som foreslår gated `web_document_fetch`-lead (`DIRECT_SOURCE_LOOKUP`/`WEB_MEDIA`/dybde 0) når NB/nettavis-metadata bærer original artikkel-URL, med fixture som inneholder slikt felt og integrasjonstest `NB COMPLETED → PENDING web_document_fetch → web_fetch COMPLETED`. Executors foreslår aldri direkte; evaluering skjer i neste loop-pass.
**Acceptance:** Original-URL fra NB kan gå gjennom eksisterende safe fetcher med scope/trigger/provenance-gater; ingen auto-bro uten typed felt + test.

### AQ-036 — Full report-kontrakt i Next.js (oppfølging AQ-031)
**Status:** DONE
**Verifisert 2026-09-19:** Rapportsiden rendrer funn (med kildebelegg-lenker/SHA), uavklarte spor og kontekstenheter (med ikke-bakgrunnssjekket-disclaimer) fra `report.json` i egne seksjoner i backend-rekkefølge; dekning fortsatt fra `/report/sections`. Smoke utvidet med `Medienevnter (0)` + tom-tekst, funn/spor/kontekst-overskrifter og 390 px overflow-sjekk på `/report` — bestått. `npm run typecheck`/bygg grønt. Levert av `ui-reporting`-subagent, verifisert av orchestrator (diff + build + live smoke).
**Prioritet:** P2
**Avhenger av:** AQ-031
**Leveranse:** Rapportsiden rendrer findings, unverified leads og context entities fra `report.json` i tillegg til media mentions og coverage fra `/report/sections`, med 390 px smoke-asserter for medieinnhold og coverage-aware tom-tekster.
**Acceptance:** Siden bruker full report-kontrakt; ingen negative funn fra uvalgte moduler; mobil-smoke dekker media-seksjonen.

### AQ-037 — Per-sak eksport dekker medienevnter (oppfølging AQ-031/AQ-032)
**Status:** DONE
**Verifisert 2026-09-19:** `export_investigation` inkluderer `media_mentions`-rader (alle rapport-/provenancefelt inkl. evidence_id og xywh_anchors); sletting beholder cascade/SET NULL. 2 nye lifecycle-tester (med og uten mentions); 6 lifecycle-tester grønne.

### AQ-038 — Forløpsstatus og robust opprettelse (brukerønske)
**Status:** DONE
**Verifisert 2026-09-19:** Detaljsiden viser FORLØP-stegbar (Opprettet → Lagt på kø → Under arbeid → Fullført/Feilet) med lead-teller (`X/Y leads ferdig`), sammendraget ved fullføring og fremdriftsmeter med `role=progressbar`, oppdatert live via eksisterende polling. Opprettelsesskjemaet har 30 s timeout med norsk feilmelding, så «Oppretter …» kan aldri henge evig. Smoke utvidet med FORLØP-asserter (inkl. 390 px) — bestått; `npm run typecheck`/bygg grønt.

### AQ-039 — NB Catalog live-parserfiks (rotårsak: tom kandidatliste)
**Status:** DONE
**Verifisert 2026-09-19:** Live-reproduksjon av brukerfeilen: NB-leads «COMPLETED» men `candidate_count=0`/`mention_count=0` — Catalog-endepunktet leverer nå hits gruppert under `_embedded.mediaTypeResults[].result._embedded.items` med `accessInfo`/`metadata.identifiers.urn`/`originInfo.issued` (compact `YYYYMMDD`), ikke de flate feltene parseren forventet. `parse_catalog_search_payload` traverserer begge former (live-gruppert + flat/fixture), kartlegger URN som issue_urn, `metadata.title` som publikasjon, `accessInfo` som access-metadata og compact datoer. Ny sanitisert live-shape-fixture (`catalog_mediatype_results.json`) + 2 parser-tester; live-probe verifiserer 20 kandidater (Maylen), 25 (Hadeland/Eltonåsen). Fullskala E2E mot live NB: personsak → `mention_count=20`, `restricted_count=5`, 0 failed, 1 mention-rad i PostgreSQL med korrekt `access_class=PUBLIC_VIEW_ONLY`. Alle tidligere feilende forsøk i leads-tabellen (executor_unavailable/AttributeError/invalid_*) skyldtes denne + worker-wiring (ADR-022) og er nå borte.
**Prioritet:** P0
**Avhenger av:** AQ-031
**Leveranse:** Parseren støtter både dagens grupperte Catalog-shape og eldre flat fixture-shape, inkludert nested access/URN/tittel og compact datoer, uten å degradere gyldige treff til tom kandidatliste.
**Acceptance:** Sanitiserte live-shape fixtures gir kandidater; live-probe gir ikke falsk null-dekning; full NB-pass kan opprette mentions fra dagens Catalog-respons uten parserrelaterte FAILED-leads.

### AQ-040 — Lovlig visning av NB-artikkelcrops i rapport
**Status:** DONE
**Prioritet:** P1
**Avhenger av:** AQ-031, AQ-032, AQ-036
**Leveranse:** Case-gatet bildeendepunkt for lagrede NB-crops, faktisk visning i Next.js/HTML og embedding i PDF når `image_embeddable=true`; restricted/non-embeddable materiale skal aldri eksponeres via denne ruten.
**Acceptance:** Samme sak + embeddable crop gir verifiserte bildebytes; annen sak eller ikke-embeddable rad gir 404; HTML/web bruker bildeendepunktet; PDF inkluderer de samme raw-store-verifiserte crop-bytene; full CI er grønn.
**Verifisert 2026-09-19:** `GET /investigations/{id}/media/image/{document_id}` krever samme investigation, `image_embeddable=true` og en Evidence-rad som peker på nøyaktig samme Document; bytes lastes via hash-verifisert raw-store og serveres inline med `nosniff`/no-store. Next.js og report.html viser cropen, report.pdf bygger inn de samme bytes. Integrasjonstesten beviser 200 for korrekt case, 404 for annen case, 404 ved manglende evidence-link og 404 når embed-policy slås av. CI run #248: Alembic, Ruff, mypy (85 kildefiler), Next.js build og pytest grønne; 596 passed, 5 skipped.

### AQ-041 — Forståelig research-start og faktisk progresjonsstatus
**Status:** DONE
**Prioritet:** P0
**Avhenger av:** AQ-025, AQ-038
**Leveranse:** Opprettelsesskjema starter automatisk research når minst ett søkeområde er valgt; detaljsiden skiller eksplisitt REQUESTED, ENQUEUED og RUNNING, viser jobb-/fasetidspunkter, automatisk polling og siste UI-lesing, og bruker fasefremdrift uten å fremstille ukjent totalarbeid som en reell prosent. Modulstatus vises med menneskelige navn og tydelige statuser.
**Acceptance:** Scoped opprettelse gir registrert research-status uten ekstra klikk; UI sier aldri at en ENQUEUED-jobb faktisk kjører; RUNNING vises som worker-startet; tomt scope forklares tydelig; 390 px smoke dekker auto-start, terminal status, stale-data-varsling og rerun.

**Verifisert 2026-09-19:** Opprettelse med minst ett valgt søkeområde auto-starter research; detaljsiden skiller REQUESTED, ENQUEUED og RUNNING uten å fremstille kø som worker-kjøring, viser jobb-/fasetidspunkter og bruker fasefremdrift i stedet for en oppdiktet totalprosent. Siste code-head ble validert i CI run #271: Alembic/Ruff/mypy grønne, 596 passed / 5 skipped, Next.js build grønt og ny Playwright/Chromium-gate bestod hele 390×844-flyten med auto-start, eksplisitt ENQUEUED/RUNNING, terminalstatus, stale/recovery, rapport og rerun.

### AQ-042 — Worker-heartbeat og live aktivitetsstrøm
**Status:** DONE
**Prioritet:** P1
**Avhenger av:** AQ-041
**Leveranse:** Ekte liveness-signal fra worker under RUNNING og en lett event-/SSE-strøm til web som kan vise siste aktivitet uten polling av uendret status. Signalet skal beskrive offentlig arbeidsfase/checkpoint, aldri modellens skjulte resonnering.
**Acceptance:** UI kan skille «worker startet» fra «nylig heartbeat mottatt» og «ingen fersk heartbeat» uten å terminalisere jobben på gjetning; reconnect er robust; heartbeat knyttes til korrekt job_id og stopper ved terminaltilstand; tests dekker stale heartbeat, reconnect og kryss-jobb-isolasjon.
**Verifisert 2026-12-09:** `GET /investigations/{id}/events` (SSE) leverer `status`/`heartbeat`/`end` med kun offentlig checkpoint-data (status, jobb-ID, fasettidspunkter, heartbeat-ferskhet). Hver tilkobling starter med lagret status uten historikkavspilling; `Last-Event-ID` fra annen jobb ignoreres; strømmen avsluttes kun på lagret terminalstatus eller når saken ikke finnes, aldri på manglende/gammel heartbeat eller Redis-feil. Web abonnerer via `EventSource` mens jobben er RUNNING, viser eksplisitt tilkoblet/gjenoppretter/avsluttet og beholder polling som autoritativ sluttstatus. 15 nye tester (`tests/test_research_events.py`) dekker formattering, ugyldig/egen/fremmed kursor, reconnect-snapshot, stale/missing heartbeat, Redis-unavailable, kryss-jobb-isolasjon (kun egen nøkkel leses), terminal avslutning og ekte Redis-roundtrip; full suite 684 passed / 5 skipped, Ruff og mypy (90 kildefiler) rene, Next.js typecheck og produksjonsbygg grønne.


### AQ-043 — V2, source-gate og intel-first gjennomgang
**Status:** DONE
**Prioritet:** P0
**Avhenger av:** AQ-024, AQ-041
**Leveranse:** OpenCode V2 er eksplisitt standard; source-router respekterer konfigurerte switches ved eksekvering av BRREG, SearXNG og NB; funn vises før teknisk aktivitet og grupperes etter kildebelegg/motstrid.
**Acceptance:** CI grønn, deaktivert kilde når aldri adapteren, 390px smoke grønn, lokal opencode V2 agent-/skill-lasting verifisert. Separat live-kildekontroll kreves.
**Verifisert 2026-12-09:** `opencode debug agents` lister prosjektagentene med `analysen-orchestrator` som default, og en avgrenset `opencode run --agent analysen-orchestrator` lastet `analysen-task-orchestration`-skillen via skill-verktøyet og svarte `SKILL_OK`. Kilde-switch: direkte BRREG-ruter gir 503 før adapterkall (`test_disabled_direct_register_routes_fail_before_network`) og lead-dispatch kaller aldri adapteren når kilden er av (`test_disabled_source_never_calls_adapter`); live 503 er også observert i AQ-044. Funn-seksjonen ligger først på detaljsiden og grupperes etter motstrid/kildestøtte/uavklart. CI (python, web, ui-smoke 390 px) grønn på pushet head; separat live-kildekontroll er dokumentert i `SOURCE_RUNTIME_AUDIT.md`.

### AQ-044 — Full funksjons- og kildeverifikasjon
**Status:** DONE
**Prioritet:** P0
**Avhenger av:** AQ-043
**Leveranse:** Kartlegg konfigurert kilde vs adapter vs executor vs direkte API; ikke presenter katalogoppføringer som fungerende automatiserte integrasjoner. Verifiser tilgang, provenance, reelle feilstater og dekning med syntetiske virksomheter/offentlige institusjoner. Test også jobbliveness, scope, rapporteksport og mobil GUI. Ingen utvidelse av personkartlegging eller tilgangskontroller.
**Acceptance:** dokumentert testmatrise med resultat per faktisk rute, ratebegrensede live-smokes, end-to-end med DB/worker og eksplisitte gaps for utilgjengelige kilder.
**Verifisert 2026-12-09:** Full matrise i `SOURCE_RUNTIME_AUDIT.md`. Live: BRREG (alle direkte ruter 200), Regnskapsregisteret, Common Crawl, GLEIF, RDAP, NB Catalog og SearXNG passerte; GDELT feilet på ekstern 429. API+worker E2E med ekte PostgreSQL/Redis: BRREG-lead fullførte med dokument/evidence/claims og råkilde, SSE viste status→fresh heartbeat→terminal, rapport/eksport/rånedlasting svarte 200. SearXNG-discovery og web-fetch-executor fullførte live; PDF og full web-ekstraksjonswaterfall er eksplisitt ikke live-verifisert i dev-miljøet. Kilde-switch av ga 503 før upstream. Full suite 687 passed / 4 skipped, Ruff/mypy/Next typecheck+bygg grønne, CI ui-smoke grønn på pushet commit. Nye funn: AQ-058 (DELETE under aktivt pass) og AQ-059 (NB-tidsbudsjett).


### AQ-045 — Integrity og kildepolicy på alle innganger
**Status:** DONE
**Prioritet:** P0
**Avhenger av:** AQ-043
**Leveranse:** Opptak av kjente lead-typer og direkte BRREG-ruter respekterer source switches; inventory-refresh blokkeres ved deaktivert kilde; PDF-ekstraksjon nekter endret råmateriale. GUI skiller scope fra faktisk automatisert støtte.
**Acceptance:** Nye regresjonstester for disabled upstream, opptak, manipulert PDF og DELETE-CORS; hele CI grønn. Ingen nye personkilder eller policy-utvidelser.
**Verifisert 2026-12-09:** Regresjoner beviser: deaktivert BRREG gir 503 på alle direkte ruter før nettverk (`test_disabled_direct_register_routes_fail_before_network`), deaktivert kilde når aldri adapteren ved lead-dispatch (`test_disabled_source_never_calls_adapter`), manipulert PDF-råsnapshot avvises før ekstraksjon (`test_pdf_process_tampered_snapshot_fails_before_extract`), og DELETE-CORS-preflight er 200 (`tests/test_runtime.py`). Rolle-inventory-jobben sjekker `named_source_enabled` før nedlasting. Opprettelsesskjemaet beskriver per modul hva som faktisk er automatisert. 35 tester i de berørte filene grønne; full suite og CI grønne. Ingen nye personkilder eller policyutvidelser.


### AQ-046 — Web-original og korrekt discovery-dekning
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Web-eksekutor lagrer hash-verifiserte originalbytes, ekstrahert tekst separat og faktisk hentetid. PDF går ikke gjennom HTML-ekstraksjon. SearXNG-discovery teller ikke som innhentet dokument. Ingen snippets blir evidens.
**Acceptance:** Regression for derived-only/unverifiable response, raw-vs-derived bytes, discovery query classes/counts and existing NB bridge. Full CI required.
**Verifisert 2026-12-09:** Web-eksekutoren lagrer originalbytes hash-verifisert og nekter tekst uten originalt snapshot (`test_web_fetch_refuses_text_without_original_snapshot`); PDF-grenen bruker dokumentbehandling, ikke HTML-ekstraksjon. SearXNG-discovery persisterer søk/metadata og query class, aldri dokument eller evidence (`test_discovery_completes_with_query_row_coverage_and_audit`, `test_discovery_respects_explicit_query_class`). NB→`web_document_fetch`-broen er dekket i `tests/integration/test_nb_media_pipeline.py`. 11 executor-tester og 14 NB-pipeline-tester grønne; live web-fetch er også kjørt (AQ-044). Full suite og CI grønne.


### AQ-047 — NB lokal crop-validering og rettighetskontroll
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Lokal ikke-transitiv crop, hel-token romlig validering, OCR/pikselbudsjett, feilgrasiøs bildeinnhenting og rettighetskontroll for råfil. Kildebelegg beskriver algoritme og partial context.
**Acceptance:** Regresjoner for adskilte treff, substring, feil rekkefølge, korte/avkortede OCR-utdrag, falsk lisens, manglende provenance og report/raw eksport; komplett CI. Native OCR mot offentlig dokument og canvas-dimensjonskontrakt skal kontrolleres separat.
**Verifisert 2026-12-09:** `test_crop_validation_rejects_unrelated_tokens` (adskilte treff, substring, feil rekkefølge, for lang horisontal/vertikal avstand), `test_crop_validation_does_not_accept_tokens_outside_retained_excerpt` (avkortet utdrag), access-policy-tester for falsk/gjenbrukt lisens, og report-/raw-eksporttester passerer. Native OCR-smoke mot syntetisk offentlig dokument passerte (target validert, naboartikkel utelatt, snittkonfidens 90.17), og live canvas-geometri fra manifest ble verifisert (5841×8337) i samme kjøring som den live NB-dokumentpipelinen. Full CI grønn.


### AQ-048 — NB native and live contract verification
**Status:** DONE
**Prioritet:** P0
**Avhenger av:** AQ-047
**Leveranse:** Separate native Norwegian OCR smoke plus NB-only live Catalog/fragment/IIIF/page correlation checks with explicit reuse gate. Diagnostic counts only; do not equate locator access to actual reusable full article.
**Acceptance:** Fixture CI, native OCR smoke, positive page correlation on a public institutional topic; actual licensed image and crop result explicitly recorded if available. No false pass for unreadable or unlicensed material.
**Verifisert 2026-12-09:** `python -m scripts.nb_native_ocr_smoke` passerte, og `python -m scripts.nb_live_document_smoke` mot offentlig institusjonstema («Stortinget») passerte: Catalog 3 119 634 treff/2 kandidater, page correlation `matched_pages=1`, manifests 5841×8337 og 4935×7110, rettighetsgodkjent native region 1600×1600 (467 207 bytes, uten skalering), OCR-crop 109 536 piksler / 6 ord / snittkonfidens 54.17. Sluttsignaler: `locator_contract_verified=true`, `live_image_verified=true`, `live_crop_verified=true`. Kun tellinger og typed utfall ble skrevet; ingen artikkeltekst eller personopplysninger. Item 2 fikk ingen bildehenting på grunn av budsjett, ikke som falsk pass.


### AQ-049 — Live contentfragments kontrakt og sikker korrelasjon
**Status:** DONE
**Prioritet:** P0
**Leveranse:** `q/fragments/fragSize` for NB, typeriktig sidebudsjett, verifiserbar URN-bundet page ordinal, regresjon mot HTTP 400.
**Acceptance:** GitHub full CI grønn; NB live contract returnerer vellykket fragment-kall og side-korrelasjon for offentlig institusjon uten nettverks-/copyright-omgåelse.
**Verifisert 2026-12-09:** Live contentfragments returnerte 200 med wire-parametrene `q`, `fragments`, `fragSize` (ingen `maxPages`), og side-korrelasjon mot IIIF-ankre passerte for offentlig institusjonstema. Enhetstesten `test_content_fragments_uses_live_contract_parameters` låser eksakte parametre, og fixture-regresjonen dekker den historiske HTTP 400-formen. Full CI grønn.


### AQ-050 — OCR-basert kolonneavgrensning
**Status:** DONE
**Prioritet:** P1
**Leveranse:** Deterministisk, konservativ segmentering av kolonnelokale avissnitt og validering med syntetisk tospaltet side; fallback når layout ikke kan fastslås.
**Acceptance:** Native OCR og full CI, ingen tekst fra nabospalte; ingen automatisk klassifisering som full artikkel.
**Verifisert 2026-12-09:** Native OCR-smoke med syntetisk tospaltet side passerte: naboartikkelen «ANNEN ARTIKKEL» havnet ikke i crop-teksten, target ble validert og konfidens rapportert. `test_multiline_column_context_includes_nearby_rows_but_not_other_articles` og `test_weak_layout_uses_anchor_only_fallback` dekker kolonnegrenser og eksplisitt fallback. Resultatet merkes fortsatt `PARTIAL_CONTEXT`, aldri automatisk som full artikkel. Full CI grønn.


### AQ-051 — Moderne NB IIIF canvas korrelasjon
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Eksakt kobling av katalogens item hash og pageid fra contentfragments til moderne IIIF canvas. Ingen heuristikk basert på sidetall eller avisnavn.
**Acceptance:** Syntetiske negative tester og NB live fragment/anker korrelasjon. Rettskontroll før enhver bildehenvendelse opprettholdes.
**Verifisert 2026-12-09:** Live canvas-URL-er av formen `.../iiif/{32-hex item}/canvas/{pageid}` ble parset eksakt til `(item_hash, pageid)` og korrelert mot fragment-locators i live-kjøringen (`matched_pages=1`). Negative tester i `tests/test_nb_adapter.py` og `tests/test_nb_iiif_geometry.py` avviser fremmed/ukjent canvas og ugyldige ankre uten sidetallsheuristikk. Rettighetsbeslutningen tas før bildekall; bildehenting ble bare gjort for PUBLIC_REUSE.


### AQ-052 — NB IIIF bilde-URL på original oppløsning
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Image API 2.x-kompatibel bildeadresse, test av nøyaktig URL og bevaring av originale kildepiksler under grenseverdier.
**Acceptance:** Live, rettighetsgodkjent bildekall uten HTTP 400; byte/piksel/timeoutgrenser, full CI, native OCR test og korrekt ikke-verifisert status ved for store bilder.
**Verifisert 2026-12-09:** Live rettighetsgodkjent bildekall mot NB passerte uten HTTP 400: native region 1600×1600, 467 207 bytes, originale kildepiksler bevart (`scaled_derivative=false`). Fullsidekallet ble avvist med `image_too_large`, og koden falt korrekt tilbake til rettighetskontrollert native ROI i stedet for å hevde at hele siden var hentet. Byte-/pikselbudsjettet er dekket av `test_page_pixel_budget_before_ocr` og geometry-testene; native OCR-smoken passerte. Full CI grønn.


### AQ-053 — IIIF manifest-verifisert nedskalert side
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Parse eksakt canvas-ID og canvas-mål fra IIIF manifest, projiser `xywh` med rasjonell aritmetikk, kontrollert live-probe av metadata. Resized bildekall, kildebelegg og faktisk OCR gjenstår.
**Acceptance:** Live dokumentert dimensjonskobling, nedskalert bilde under byte-/pixelgrense, originale kildemål og transform publisert som dokumentprovenance, reell OCR uten å forveksle bildederivat med original.
**Verifisert 2026-12-09:** Live skaleringsprobe (fullside og native ROI tvunget utilgjengelige; ekte NB-nettverk, manifest, bilde og Tesseract) hentet nedskalert side 1461×2085 (~1,0 MB) under byte-/pikselgrensene fra canvas 5841×8337, projiserte alle 38 ankre og fikk godkjent OCR-crop: 75 112 piksler, 105 ord, snittkonfidens 49.48. Provenance lagrer `source_canvas`, rastermål, `page_raster_is_derivative=true` og `page_image_type=scaled_full_page`; `source_crop` er eksplisitt `None` for et derivat. Fant og fikset en reell kontrollfeil: NB cappet forespurt bredde 1800 til 1461, så `fetch_scaled_page_image` godtar nå enhver bredde ≤ forespurt, men avviser fortsatt oppskalert raster (nye positive/negative adaptertester).


### AQ-054 — Produsert skalert avisutsnitt
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Selektiv skalering kun etter typed image-too-large, eksakt manifest-binding, validerte bitmap-dimensjoner, rasjonell ankermapping, rettighetskontroll før nye kall, image-derivative provenance.
**Acceptance:** Live godkjent scaled fetch, korrekt transform, OCR crop og report-citation; negative tester for falsk canvas og lisens; komplett CI.
**Verifisert 2026-12-09:** Live skaleringsprobe godkjente scaled fetch, projiserte 38/38 ankre og produserte OCR-crop (AQ-053). Negative tester dekker fremmed/ukjent canvas og manglende manifestmål (`test_manifest_rejects_foreign_ambiguous_and_missing_dimensions`), projeksjon utenfor/ gjettede koordinater (`test_projection_rejects_guessed_or_outside_coordinates`), rettighetsrecheck før nettverk (`test_scaled_fetch_rechecks_rights_before_network`), feil aspektforhold og oppskalert bredde. Report-citation for media mention med derivat-provenance uten `source_crop` er dekket i `tests/integration/test_nb_media_pipeline.py`. Full CI grønn.


### AQ-055 — Native anchor ROI fremfor uleselig nedskalering
**Status:** DONE
**Prioritet:** P0
**Leveranse:** IIIF 2.x region→native pixels med eksakt kildeoffset og streng dimensjonskontroll; bounded 1600² og ingen helside-rålagring.
**Acceptance:** Live returnerer gyldig ROI og OCR med norsk modell; korrekt originalkoordinat i evidens og negativer mot fremmed canvas/ROI. Den kanoniske produksjonsruten må kobles inn etter live-verifikasjon.
**Verifisert 2026-12-09:** Live ROI returnerte `x=0, y=791, width=1600, height=1600` og OCR med norsk modell (6 ord, snittkonfidens 54.17). `test_native_iiif_region_keeps_exact_canvas_offset`, `test_native_region_rejects_unknown_canvas_and_invalid_anchor`, `test_native_crop_provenance_is_absolute_and_unambiguous` og `test_native_crop_provenance_rejects_out_of_canvas_and_bogus_offsets` dekker eksakt offset og negativer; `tests/integration/test_nb_media_pipeline.py` beviser absolutt canvas-crop i PostgreSQL. Produksjonsruten er koblet inn i `nb_media`-executoren med rettighetsrecheck før native ROI-kall.


### AQ-056 — Dekodet rasterbudsjett og native ROI i worker
**Status:** DONE
**Prioritet:** P0
**Leveranse:** Faktisk byte-/pixelgrense før OCR og rettighetsvalidert native ROI fallback i worker, med original canvas og ROI-offset i evidens. Skalering kun ved ROI-unavailable.
**Acceptance:** Live NB bilde/safe crop, regressjoner for over-45-MP-funksjon og rapportbelegg; full CI.
**Verifisert 2026-12-09:** Live NB-kjøring fikk avvist for stor fullside og gikk deretter gjennom rettighetsvalidert native ROI til godkjent bilde og OCR-crop. `test_page_pixel_budget_before_ocr` dekker pikseltaket før OCR, geometry-testene avviser fremmed/ugyldig ROI, og `tests/integration/test_nb_media_pipeline.py` beviser rapportbelegg med absolutt canvas-crop i PostgreSQL. Worker-ruten bruker `fetch_permitted_native_region`/`fetch_anchored_page_region` med rettighetsrecheck, og skalerer bare når native ROI ikke kan brukes. Full CI grønn.


### AQ-057 — Opphav og OCR-kvalitet i mediekort
**Status:** DONE
**Prioritet:** P1
**Leveranse:** Knytt NB Evidence.locator.source_crop og OCR-diagnostikk til typed report og GUI, aldri vis source_crop ved skalert bilde eller utilstrekkelig provenance.
**Acceptance:** Real PostgreSQL/API report roundtrip, TypeScript build, Playwright-smoke, negative unit tests.
**Verifisert 2026-12-09:** `report_build._safe_native_source_crop` slipper bare gjennom heltallige, ikke-boolske og gyldige kildekoordinater fra native ROI; `ReportCitation.source_crop` og OCR-diagnostikk er typed i report-kontrakten. Web-rapporten viser kildeutsnittet bare når `source_crop` finnes og `image_embeddable` er sann. Negative enhetstester dekker feil type, bool, utenfor bildet og manglende provenance (`tests/test_report_build.py`), og PostgreSQL/API-roundtripen er dekket i `tests/integration/test_nb_media_pipeline.py`. 79 rapporttester grønne, TypeScript typecheck/produksjonsbygg grønt, og Playwright-smoken er grønn i CI.


### AQ-058 — DELETE av aktiv sak kolliderer med kjørende research-pass
**Status:** DONE
**Prioritet:** P1
**Avhenger av:** AQ-041
**Leveranse:** `DELETE /investigations/{id}` skal avvises eksplisitt (eller kansellere jobben ryddig) mens research er REQUESTED/ENQUEUED/RUNNING; workerens terminale audit skal aldri feile på fremmednøkkel og brenne retries.
**Acceptance:** Regresjonstest som sletter under aktivt pass; eksplisitt HTTP-status og audit; ingen forsvunnet sak med fortsatt kjørende jobb; full CI.
**Verifisert 2026-12-09:** `delete_investigation` leser research-state under samme radlås og kaster `InvestigationBusy` for REQUESTED/ENQUEUED/RUNNING; ruten svarer 409 med eksplisitt årsak og sletter ingenting. Etter at passet er terminalt går sletting som før (204). 3 nye parametriserte regresjonstester (requested/enqueued/running) beviser 409, bevart sak, og 204 etter terminal audit; 9 lifecycle-tester grønne.


### AQ-059 — Tids-/itembudsjett for NB-media per lead
**Status:** DONE
**Prioritet:** P1
**Avhenger av:** AQ-031
**Leveranse:** Avgrense antall katalogene items og total ventetid per NB-lead; hopp over/backoff ved gjentatte DH-lab 5xx i stedet for å vente per item; rapporter delvis dekning eksplisitt.
**Acceptance:** Et WEB_MEDIA-pass kan ikke holdes i mange minutter av én NB-lead; coverage viser forsøkt/fullført/hoppet over; live- eller fixture-regresjon; full CI.
**Verifisert 2026-12-09:** Eksisterende item-cap (`MAX_ISSUES_PER_QUERY=25`) er supplert med (1) wall-clock-budsjett `NB_LEAD_TIME_BUDGET_SECONDS=120` kontrollert mellom items og rapportert som `stop_reason=time_budget_reached`, og (2) circuit breaker etter 3 påfølgende DH-lab-feil; resterende items hoppes over i stedet for å betale en timeout hver. `concordance_skipped_count` flyter fra executor via coverage-ledger og report.json til web/rapport, og `concordance_skipped` finnes i `LEAD_EXECUTED`-auditen. To nye PostgreSQL-integrasjonstester beviser 8 items → kun 3 DH-lab-kall + 5 skipped, og at tidsbudsjettet stopper løkken med eksplisitt stop reason. 14 NB-pipeline-tester og full suite 692 passed / 4 skipped grønne; Ruff/mypy/Next-bygg grønt.
