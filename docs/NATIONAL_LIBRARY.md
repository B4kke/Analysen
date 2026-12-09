# Nasjonalbiblioteket — canonical source contract

Dette dokumentet er autoritativt for integrasjon av Nasjonalbiblioteket (NB), DH-lab og IIIF i Analysen.

Målet er ikke å rapportere at et navn «finnes i en avis». Målet er å hente den rikeste lovlig tilgjengelige konteksten, bevare provenance og tilgangsstatus, avklare identitet og presentere faktisk innhold i rapporten.

## Scope

NB brukes primært under `WEB_MEDIA` og ved eksplisitte historiske behov under `HISTORICAL_WEB`.

En direkte NB-lookup på investigation-target er tillatt når relevant scope er aktivt. En avisforekomst av en ny person eller organisasjon gir aldri automatisk autorisasjon til å undersøke den entityen videre.

## Offisielle tjenester

### Catalog API

Base:
`https://api.nb.no/catalog/v1`

Bruk:
- metadata- og OCR-fulltekstsøk,
- resultatantall og aggregasjoner,
- item metadata,
- access metadata,
- side-lokalisering via content fragments,
- metadata/structure/IIIF-resolvering.

For avisresearch brukes `searchType=FULL_TEXT_SEARCH`.

### Catalog content fragments

`/items/{item_id}/contentfragments`

Brukes som page locator, ikke som primær article-text-provider.

Live-prober 2026-09-18 viste at selv store `fragSize`-verdier kunne returnere bare:

`... <em>Maylen Sorkness Andersen</em> ...`

Implementasjonen må derfor aldri anta at dette endepunktet gir artikkeltekst.

### IIIF Content Search

`/contentsearch/{item_id}/search?q=...`

Returnerer OCR-token og målkoordinater, typisk `xywh=x,y,w,h`, bundet til konkret canvas/page URN.

Dette brukes som tekstanker for:
- eksakt sidetreff,
- article-region extraction når sidebildet lovlig kan behandles,
- presis evidence-locator.

### Metadata / structure / manifest

Brukes for:
- issue-/page-URN,
- siderekkefølge,
- sidebredde/-høyde,
- scan resolution,
- identifikatorer,
- publikasjon/dato,
- eventuelle image services,
- rights/access metadata.

Ikke anta at avisobjektet har ferdig artikkelsegmentering. I live-testene bestod structure i hovedsak av sidene og deres ressurser/geometri.

### DH-lab

Base:
`https://api.nb.no/dhlab`

Viktigste første endepunkt:
`POST /conc`

Input skal minst inneholde:
- URN-er,
- query,
- bounded window,
- bounded limit.

DH-lab-konkordans er primær kilde til keyword-in-context når Catalog bare lokaliserer treffet.

Kontekst fra `/conc` er `PARTIAL_CONTEXT`, aldri automatisk `FULL` article text.

Andre DH-lab-operasjoner kan brukes målrettet når informasjonsbehov tilsier det, blant annet:
- collocations,
- concordance counts,
- places,
- dispersion,
- frequencies/ngrams,
- metadata/identifiers.

Disse er analysehjelp, ikke selvstendige bevis på identitet.

## Live referanser fra 2026-09-18

### Maylen Sorkness Andersen

Eksakt OCR-fulltekstsøk i aviser gav 10 issue candidates:
- Aftenposten — 1994-12-16 — side 72
- Akers Avis Groruddalen — 2001-08-29 — side 12
- Hadeland — 2005-12-13 — side 17
- Hadeland — 2007-08-06 — side 23
- Hadeland — 2007-08-27 — side 27
- Hadeland — 2007-10-05 — side 35
- Hadeland — 2008-02-29 — side 17
- Hadeland — 2020-12-23 — side 25
- Hadeland — 2025-12-19 — side 29
- Romerikes Blad — 2026-05-19 — side 30

Disse er discovery-/mention-candidates. De er ikke automatisk samme person som investigation-target.

På Romerikes Blad 2026-05-19 returnerte IIIF Content Search eksakte OCR-koordinater for Maylen/Sorkness/Andersen på side 30. Materialet var samtidig tilgangsbegrenset. Dette er referansecaset for «locator tilgjengelig, sideinnhold ikke fritt kopierbart».

Flere åpne Hadeland-treff demonstrerte at sidebildet kan være tilgjengelig selv om separat full-OCR-endepunkt ikke nødvendigvis returnerer fri fulltekst. `viewability` og «kan lagres/republiseres» må derfor behandles som forskjellige spørsmål.

### Eltonåsen

Eksakt avissøk på `Eltonåsen` gav tusenvis av issue candidates.

Dette er canonical stress-case for:
- pagination,
- result caps,
- query refinement,
- dedup,
- coverage,
- stop rules.

Systemet skal aldri forsøke å hente alle sider fra et slikt stedsøk.

## Desired vertical pipeline

```text
target / verified alias
  -> deterministic nb_newspaper_search lead
  -> Catalog FULL_TEXT_SEARCH
  -> immutable raw Catalog snapshot
  -> issue candidates
  -> access/rights normalization
  -> contentfragments page locator
  -> IIIF Content Search xywh
  -> DH-lab /conc
  -> MediaMentionCandidate
  -> entity resolution
  -> rights gate
       -> restricted: context + metadata + NB link
       -> permitted: page image -> anchored article segmentation -> OCR/crop
  -> typed extraction
  -> Evidence / ClaimCandidate
  -> verifier
  -> ReportDocument.media_mentions
  -> JSON / HTML / PDF / web
```

## Lead and trigger contract

Ny allowlisted lead type:
`nb_newspaper_search`

Initial lookup for an explicit person target must be deterministic when `WEB_MEDIA` is selected; it skal ikke avhenge av at planner «oppdager» NB.

Bruk en eksplisitt target-level/direct-source trigger, for eksempel `DIRECT_SOURCE_LOOKUP`. Ikke misbruk `WEAK_SOURCE_ONLY` eller en passiv `MEDIA_CORROBORATION`-trigger som initial seed.

Verified aliases may create additional deduplicated exact-name NB leads.

## Required typed models

Implementasjonen skal ha typed contracts tilsvarende:

### NBSearchCandidate
- item_id
- publication
- issued_at
- issue_urn
- access metadata
- rank/result position

### NBPageHit
- item_id
- issue_urn
- page_urn
- page_number
- query
- text anchors / xywh
- thumbnail when provided

### NBAccessDecision
- normalized state
- original upstream access fields
- allow_metadata
- allow_context
- allow_full_text_storage
- allow_page_fetch
- allow_derived_crop
- allow_report_embed
- reason

### MediaMentionCandidate
- target/query
- publication
- published_at
- page number
- issue/page URN
- text availability
- context excerpt
- headline/body/caption if actually extracted
- identity state
- access/license metadata
- source URL
- evidence/document references

## Item-level rights and access

NB er en mixed-rights source. Source-level `PUBLIC_WEB` er ikke nok til å bestemme hva et enkelt avisobjekt kan brukes til.

Persistér upstream fields when present, including:
- `accessAllowedFrom`,
- `viewability`,
- `isPublicDomain`,
- license/license code,
- rights URI,
- attribution,
- original access metadata.

Normaliser til konservative typed states, for eksempel:
- `PUBLIC_REUSE`
- `PUBLIC_VIEW_ONLY`
- `LIBRARY_ONLY`
- `NB_ONLY`
- `UNKNOWN`

Policy must fail closed. Ukjent/ufullstendig rights metadata skal aldri oppgraderes til «kan embeddes».

`viewability=ALL` betyr ikke automatisk at full side eller crop fritt kan republiseres.

`PUBLIC_VIEW_ONLY` behandles eksplisitt som visnings-/analyseadgang, ikke
gjenbruksrett: siden kan hentes når item-policy tillater det og brukes i minnet
for en avledet, target-validert crop, men full side skal ikke persisteres.
Avledet crop/tekst kan bare lagres når `allow_derived_crop` eksplisitt er
satt; `allow_report_embed=false` betyr at bildet aldri embeddes i eksporten.

Ingen bypass av innlogging, bibliotektilgang, token, betalingsmur, CAPTCHA eller andre tilgangskontroller.

## Text availability

Hver media mention skal deklarere:
- `FULL`
- `PARTIAL_CONTEXT`
- `UNAVAILABLE`

`FULL` krever at full artikkeltekst faktisk er lovlig tilgjengelig og hentet.

`PARTIAL_CONTEXT` brukes for DH-lab-concordance eller annet begrenset lawful context.

`UNAVAILABLE` brukes når systemet bare kan dokumentere treff/side/metadata/link.

Rapport/UI må aldri kalle en concordance «full artikkeltekst».

## Permitted page/image extraction

Kun når item-level policy eksplisitt tillater behandling:

1. hent original side/image bytes,
2. lagre immutable raw snapshot før avledet behandling,
3. bruk IIIF `xywh` som anchor,
4. bruk Pillow + pytesseract `image_to_data(lang="nor")` for word/line/block geometry,
5. finn OCR-regionen som inneholder target expression,
6. ekspander konservativt til sannsynlig artikkelregion,
7. valider at target fortsatt finnes i cropen,
8. lagre crop som eget immutable derived document,
9. OCR cropen på nytt,
10. lagre crop coordinates + parent page URN + hashes.

Vision-modellen er bare `DOCUMENT_QUALITY` fallback for layout/region-detection. Den skal ikke brukes som ansiktsidentifikasjon.

## Full article recovery priority

Foretrekk i denne rekkefølgen:
1. offentlig original nettartikkel gjennom eksisterende safe DocumentFetcher,
2. NB fulltext der upstream rights eksplisitt tillater det,
3. OCR fra rettighetsgodkjent avis-/article crop,
4. DH-lab partial context,
5. metadata + page locator + direkte NB-link.

Hvis NB/nettavis metadata gir original target URL, opprett et vanlig gated `web_document_fetch` lead. Search/discovery metadata alene er ikke evidence.

## Identity semantics

Et exact-name hit er `MediaMentionCandidate`, ikke target identity.

Navn alene kan aldri bli MATCH.

Bruk eksisterende entity-resolution-signaler:
- verifisert sted,
- virksomhet/organisasjon,
- tidslinje,
- fødselsår/dato der lovlig og nødvendig,
- verified aliases,
- andre dokumenterte relasjoner.

Ambiguity skal ende i `UNRESOLVED` når kildene ikke er sterke nok.

## Extraction semantics

Typed extractor output may include:
- headline,
- article_text,
- summary,
- target_context,
- persons,
- organizations,
- places,
- dates,
- roles,
- caption_text,
- claim_candidates.

LLM-output er forslag, aldri evidence. Claims må peke til concrete Evidence IDs og gå gjennom eksisterende verifier/citation gate.

## Provenance

Canonical chain:

`NB response/page -> raw snapshot -> Document -> Evidence -> Claim -> Verification -> Report citation`

Evidence locator for NB skal kunne bevare:
- item ID,
- issue URN,
- page URN,
- page number,
- query,
- concordance window,
- xywh,
- publication,
- issue date,
- upstream access/license fields.

Raw API-responses brukt til evidence lagres før parsing/normalisering.

## Report contract

Utvid `ReportDocument` med `media_mentions`.

Hver report media mention skal minst kunne inneholde:
- publication
- published_at
- page_number
- headline
- summary
- text_excerpt
- text_availability
- identity_state
- issue_urn
- page_urn
- source_url
- access_class
- license_code
- image_document_id
- image_embeddable
- citations

Når crop/fulltekst kan inkluderes lovlig, viser Next.js/HTML cropen via det case-gatede `GET /investigations/{id}/media/image/{document_id}`-endepunktet og PDF bygger inn de samme hash-verifiserte raw-store-bytene. Endepunktet svarer bare når `image_embeddable=true`, dokumentet er knyttet til samme investigation og mentionens Evidence peker på samme Document.

Når innhold ikke kan inkluderes, vis metadata, lawful context og direkte NB-link med eksplisitt access forklaring.

JSON, HTML, PDF og Next.js må konsumere samme canonical report contract.

## Coverage

`WEB_MEDIA` coverage skal registrere:
- NB providers/endpoints forsøkt,
- query class,
- query count,
- candidate count,
- page-located count,
- concordance count,
- full-text count,
- restricted count,
- fetched page/crop count,
- unavailable/restricted sources,
- tidsrom,
- stop reason.

«Ingen funn» er bare gyldig innen dokumentert coverage.

## Budgets and stop rules

En NB-search må være bounded:
- max issues per query,
- max pages per issue,
- max page/image fetches,
- max concordances,
- wall-clock-budsjett per lead med eksplisitt `stop_reason`,
- circuit breaker ved gjentatte DH-lab-feil; hoppede forsøk rapporteres i coverage,
- dedup på item/page/query,
- stop ved gjentatte/dupliserte resultater,
- stop når identity forblir unresolved etter relevante signaler,
- stop når rights/access blokkerer videre lovlig innhenting,
- stop når information need er besvart.

## Required tests

CI skal ikke være avhengig av live NB.

Bruk sanitiserte fixtures basert på live response-shapes. Ikke commit beskyttet full artikkeltekst.

Minimum:
- exact-name Catalog response parsing,
- contentfragments behandles som locator, ikke full text,
- IIIF xywh parsing,
- DH-lab concordance -> `PARTIAL_CONTEXT`,
- access matrix fail-closed,
- restricted case never calls page-image downloader,
- permitted case: page -> crop -> OCR -> evidence,
- same-name hit remains UNRESOLVED without corroboration,
- report JSON/HTML/PDF exposes same media mention semantics,
- rerun idempotency,
- PostgreSQL migration from current head and fresh database.

Optional live contract probe:
`scripts/nb_probe.py`

Probe can use Maylen Sorkness Andersen and Eltonåsen to verify current endpoint shapes, but live results are diagnostics, not deterministic CI assertions.

## Files expected in implementation

Suggested new files:
- `apps/api/app/domain/nb_media.py`
- `apps/api/app/sources/national_library.py`
- `apps/api/app/services/nb_access_policy.py`
- `apps/api/app/services/nb_article_locator.py`
- `apps/api/app/services/nb_article_extract.py`
- `apps/api/app/services/executors/nb_media.py`
- `apps/api/app/repositories/media_mentions.py`
- `db/migrations/versions/0006_nb_media.py`
- `tests/fixtures/nb/`
- `tests/test_nb_access_policy.py`
- `tests/test_nb_adapter.py`
- `tests/test_nb_article_extract.py`
- `tests/integration/test_nb_media_pipeline.py`
- `scripts/nb_probe.py`

Existing integration points:
- `config/sources.yaml`
- `apps/api/app/core/config_models.py`
- `apps/api/app/domain/scope.py`
- `apps/api/app/services/source_router.py`
- `apps/api/app/services/lead_executor.py`
- `apps/api/app/services/research_loop.py`
- `apps/worker/app/tasks.py`
- `apps/api/app/domain/report.py`
- `apps/api/app/services/report_build.py`
- `apps/api/app/services/report_render.py`
- `apps/web/app/types.ts`
- `apps/web/app/investigations/[id]/report/page.tsx`

## Definition of done

NB-stacken er ikke ferdig før en kontrollert E2E-test beviser:

`person target -> deterministic NB seed -> lead gate -> source router -> NB adapter -> raw snapshot -> page/concordance -> rights gate -> MediaMention -> entity resolution -> evidence/claim -> verifier -> coverage -> ReportDocument -> JSON/HTML/PDF/web`

External NB/model boundary kan fakes i E2E. Database, repositories, research-loop, provenance, verifier og report builder skal være ekte.


## AQ-047: Lokal utsnittsvalidering v2

- Separate treff på en side skal ikke utvide et utsnitt på tvers av artikler/kolonner. Første gyldige IIIF-anker definerer et fast lokalt nabolag; utvidelse er ikke transitiv. Dette er et kontekstutsnitt, ikke komplett artikkelsegmentering.
- Re-OCR validerer én sammenhengende, lokalt plassert sekvens av hele tokens i lagret tekst; ikke substring, urelaterte treff eller identitet. Linjeskift beholdes. PNG er uendret utsnitt av sidepiksler; kun OCR-tolkningen er derivert.
- 45 MP pikselbudsjett, 45 s Tesseract-timeout, 30 000 ord per OCR-pass, asynkron CPU-offload. Feil ved sidebildet degraderer til metadata/lovlig kontekst.
- Gjenbruk krever eksplisitt, eksakt lisensbelegg; visning er ikke gjenbruk. Både raw-download og bildeendepunkt krever den samme saks- og evidensbundne embedding-tillatelsen.
- IIIF Image API 3.0 kan returnere nedskalert full/max ved maxArea/maxWidth/maxHeight; ikke gjett transform for ankre utenfor bildet. Full verifikasjon av canvas-to-image transform gjenstår. Se https://iiif.io/api/image/3.0/ og https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html.

Native OCR: `python -m scripts.nb_native_ocr_smoke` (Linux, Tesseract + nor traineddata, DejaVuSans). Separate workflow uses actual OCR on synthetic public-document imagery and asserts byte hashes, exact stored crop pixels, local text validation and exclusion of an unrelated region. Crop OCR uses grayscale/autocontrast and PSM 6; full page uses PSM 3. Source pixels remain unchanged. OCR mean confidence is a diagnostic of character recognition, never factual or identity confidence. Diagnostic nb_probe only downloads images with explicit reuse permission and no longer prints fragment or concordance text.

Separate NB-only live verification: `python -m scripts.nb_live_document_smoke`. Bounded institutional-topic search (2 issues, 2 pages), checks Catalog, contentfragments, IIIF and page correlation. At most one image fetch, only if search and fresh identity-matched detail metadata explicitly permit reuse. Does not persist or print original content. Boolean flags distinguish real locator verification, image retrieval and OCR crop verification; no permitted image means unverified image/crop rather than success. Fixture CI and native OCR gate remain independent.


### Live-kontrakt: Contentfragments (2026-12-01)
- NB sin HTTP-kontrakt er `q`, `fragments`, `fragSize` ved `/catalog/v1/items/{id}/contentfragments`; tidligere `query`/`maxPages` gav HTTP 400 (verifisert i GitHub Actions 2026-11-21). Kilde: offisiell katalog-OpenAPI og NBs DHLAB-eksempel.
- `fragments` er antall tekstsnutter, ikke antall forskjellige sider. Applikasjonen dedupliserer på `pageid` og tar et separat sidebudsjett. Selve snippet-teksten regnes aldri som artikkeltekst.
- Hvis `pageNumber` mangler, utled ordinal kun fra eksakt `item_id + '_' + sidetall`. Alle andre URN-formater gir uavklart sidetall og skal ikke gjette ved IIIF-korrelasjon.


### AQ-050 — Kolonnelokal kontekstekstraksjon
OCR-ord grupperes i horisontale linjer etter baseline og splittes på store mellomrom. Et eksakt IIIF-anker velger linje i et fast horisontalt nabolag; bare nabobaselinjer med forankret overlapp og begrenset vertikal avstand kan legges til. Kryssing til nabospalte, store blankrom, ustabile eller for vide regioner avvises. Maks 14 linjer og 40 % sidehøyde. Resultatet er fortsatt `PARTIAL_CONTEXT`, aldri komplett artikkel.


### IIIF moderne canvas-URL (observasjon 2026-12-01)
Live NB returnerer `https://api.nb.no/catalog/v1/iiif/<32-hex item-id>/canvas/<eksakt URN:NBN pageid>`. Dette er forskjellig fra eldre `/items/<id>/canvas/<heltall>`. Matcher derfor både *eksakt katalog-ID* og *eksakt full side-URN* fra contentfragments, uavhengig av sidetall. Feil kilde-ID, feil full URN, ukjent vertsnavn eller protokoll avvises. Testfunn fra Oplandenes Avis og Fædrelandet, 1881, er offentlige historiske avisreferanser.


### NB IIIF Image API-versjon
Live bildenedlasting ved `/full/max/0/default.jpg` gav HTTP 400 (2026-12-01), etter at eksakt canvas-korrelasjon var verifisert. NBs IIIF 2.x-eksempler benytter `/full/full/0/default.jpg`. Full original forsøkes først. Hvis originalen avvises med `image_too_large`, kan verifisert native ROI eller skalert derivative brukes etter kontrakten i neste avsnitt; ellers gis crop/bilde utilgjengelig. Ingen koordinater rekonstrueres ved blind nedskalering.


### NB manifest for bevisbar koordinattransformasjon
Full oppløsning via IIIF 2.x kan gi `image_too_large`. Vi bruker ikke blind nedskalering. `manifest_canvas_geometry` krever en *unik eksakt* katalog-ID + side-URN i IIIF Presentation manifest, med gyldige bredde-/høydemål. `project_anchors` bruker heltallsaritmetikk for konservativ, utad avrunding ved nedskalering. Skalert flyt er koblet til produksjon; kravene og verifiseringen er beskrevet i AQ-053/AQ-054.


### Manifest-bundet skalert IIIF-raster (AQ-053)
Native full-size raster begrenses av 32 MiB og 45 MP. Kun når originalen avvises med `image_too_large` kan den kanoniske NB-adapteren etter ny rettighetskontroll hente **eksakt verifisert** canvas-geometri fra begrenset IIIF manifest (maks 4 MiB). Dersom verifiserte in-kanvas-anchors finnes, forsøkes først native IIIF ROI. Hvis ikke, eller native ikke ga resultat, kan `/full/1800,/0/default.jpg` (IIIF 2.x) brukes. Flyten er:

```text
full original
  -> native IIIF ROI (native piksler; ingen skalering)
  -> scaled full-page derivative
  -> crop utilgjengelig
```

For skalert fullpage kreves korrekt aspect ratio, output under 32 MiB/45 MP, ingen upscale, og `1 <= width <= requested_width`. NB kan cappe forespurt bredde, så output trenger ikke være nøyaktig 1800 px; eksempelvis er 1461 px for et server-cappet 5841×8337-canvas gyldig. `SCALED_PAGE_WIDTH=1800` er *forespurt maksbredde*, ikke kravet om returnert bredde. Originale `xywh` transformeres til raster med heltallsmatematikk. `page_image_type` skiller `native_iiif_region`, `scaled_full_page` og `original_full_page`; `page_raster_is_derivative` skiller original fra derivative. `source_crop` kreves kun for verifisert `native_iiif_region`, ikke for `scaled_full_page`. Sammenkoblet belegg registrerer original canvas, source/raster-koordinater og sha256. `page_sha256` er hash av nedlastet side/region/scaled-raster, ikke hash av stor urørt originalsiden; `crop_sha256` er hash av output-cropen; `raster_sha256` speiler `page_sha256`. Rettighetsbegrenset innhold persisteres ikke. Live OCR er verifisert separat i AQ-054; `scripts/nb_live_document_smoke.py` krever faktisk crop OCR. `unvalidated` er ikke ekvivalent med dokumentert artikkel.

Live-test `scripts/nb_live_document_smoke.py` skiller nå native bilde, skalert derivat, validerte kildepunkter og faktisk crop OCR. Kan returnere `unvalidated` for korrekt transformert men ikke OCR-verifisert tekst; status er ikke ekvivalent med dokumentert artikkel.


### Negative regresjoner for rastertransform
Syntetisk 1600×1200 canvas med 400×300 raster transformerer originalt `xywh=400,240,480,80` nøyaktig til `xywh=100,60,120,20` samtidig som originalankeret beholdes uendret i evidens-lokatoren. Tester blokkerer nettverk på nektet rettighet og avviser manifest/bilder med avvikende aspect ratio. Ingen full-artikkelstatus utledes av dette.


### Native region around an anchor
IIIF Image API 2.x støtter `/{x},{y},{w},{h}/full/0/default.jpg`. En ny bounded native ROI-pipeline prøver et inntil 1600×1600 piksel kildeområde rundt første gyldige anker, kun etter verifisert manifest-/side-ID og rettighetsbeslutning. Dette gir mye bedre tekstpiksler enn nedskalert helside, uten å laste ned hele 5841×8337-siden. Den faktiske responsen må være nøyaktig de etterspurte native pikseldimensjonene; ellers avvises den. Verifisering i live-testing før full produksjonsbruk.


**Live feilårsak:** en komprimert helside kan være under 32 MiB, men likevel overskride 45 MP ved dekoding. Både `NBClientError.image_too_large` (bytegrense) og `NBExtractError.image_too_large` (pikselgrense) utløser nå rettighets- og manifestbundet ROI-fallback. Sjekken skjer før OCR; korrupte/ukjente medier autoriserer ikke nye bilde-URL-er. Source-origin og originale xywh beholdes separat fra rasterxywh.


### Eksakt kildeutsnitt på original canvas
`nb_article_crop`-belegget lagrer nå både `crop` (posisjon i hentet ROI-raster) og `source_crop` (absolutt posisjon på originalens canvas), beregnet kun for dokumentert **native, u-skalert** ROI. Ugyldig/geometrisk inkonsistent relasjon blokkerer lagring. For skalert helside settes `source_crop=null`, siden invers mapping ikke er en eksakt pikselidentitet. Originale IIIF-ankre og rasterankre er alltid separate.


### Kildekoordinater i rapportens API og GUI
`ReportCitation` har valgfrie `source_crop` og `ocr_confidence` felt. Kun native IIIF-crop med gyldig original canvas/rect og NB evidence-type kan vise absolutt koordinat, aldri automatisk for skalert bilde. OCR-prosent er egen diagnostikk og skal tydelig skilles fra faktaverifikasjon. Mediekortet viser koordinat bare når bildeembedding er eksplisitt tillatt.
