# Observability

## Strukturert event
Alle jobs/logs bør bære: `investigation_id`, `job_id`, `agent_role`, `tool/source`, `query/action`, `duration_ms`, `result_count`, `model`, `input_tokens`, `output_tokens`, `retry_count`, `error_code`.

## Produktmetrics
- URLs discovered/fetched/deduped
- official records fetched
- entities/candidates/merges/manual reviews
- claims by status
- contradictions
- leads opened/resolved
- citations per material claim
- model calls by role
- source errors/schema drift
- report generation latency

## Audit vs debug logs
Audit er append-only og brukerorientert: hvem gjorde hva med investigation. Debug logger tekniske detaljer og skal redigere persondata/secrets.

## Tracing
Legg senere OpenTelemetry rundt source calls, queue jobs og model calls. Ikke send rå persondata til ekstern telemetry-provider uten eksplisitt vurdering.


## Worker heartbeat og live-strøm (AQ-042)
API-detaljen beriker RUNNING med et jobb-/saksbundet Redis-livstegn fra workerens faktiske event loop. Pulsintervall 10 s; fersk inntil 30 s; TTL 120 s. Redis-feil, manglende eller gammelt livstegn terminaliserer aldri en jobb. CPU-blokkering kan gi gammelt livstegn selv om worker arbeider.

`GET /api/v1/investigations/{id}/events` er en lett SSE-strøm som kun bærer offentlig checkpoint-data: passstatus, jobb-ID, fasettidspunkter og heartbeat-ferskhet. Den bærer aldri modellresonnering, prompt, evidens eller persondata. Hver tilkobling innledes med gjeldende lagrede status; hendelseshistorikk spilles ikke av, så en gammel nettleserkursor kan ikke gjenopplive en tidligere jobb. `Last-Event-ID` fra en annen jobb logges og ignoreres. Strømmen avsluttes ved terminal passstatus eller når saken ikke lenger finnes, og klienten lukker så strømmen.

Reconnect er klientstyrt (`EventSource`) og skal aldri tolkes som terminaltilstand: GUI viser eksplisitt «tilkoblet», «gjenoppretter» eller «avsluttet», og beholder eksisterende polling av detaljruten som autoritativ kilde til sluttstatus. En heartbeat som blir gammel gir `stale`, ikke `COMPLETED`/`FAILED`.
