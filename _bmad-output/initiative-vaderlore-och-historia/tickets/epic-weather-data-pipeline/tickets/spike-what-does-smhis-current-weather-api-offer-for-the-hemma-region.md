---
id: 3
type: spike
title: "What does SMHI's current-weather API offer for the hemma region?"
parent: epic-weather-data-pipeline
covers: [RT-05]
related: [FR-WEB-05, FR-DAT-02, NFR-OPS-01, A-01]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: []
refined: true
hitl: true
risk: low
---

# What does SMHI's current-weather API offer for the hemma region?

## Description

The today-versus-past corner (a Should) compares today's weather with the same date in the past for the hemma region: Stockholm, Uppsala, Södertälje, Norrtälje and Västerås. Waiting on the answer: epic-website-experience story 6.

**Question for deep recon:** Which SMHI open-data APIs give current observations or forecasts for temperature and precipitation or cloudiness; under what licence and rate limits; and which stations in the hemma region have long records that match the historical series?

## Approach

1. Run bmad-deep-recon with the question above.
2. Call the API once for one hemma station to confirm format.
3. Record failure behaviour (outages, changes) for graceful degradation (NFR-OPS-01).

## Acceptance Criteria

1. **API sheet:** Endpoints, variables, licence, rate limits and a sample response.
   Verify: _bmad-output/initiative-vaderlore-och-historia/research/smhi-api/
2. **Stations:** Each hemma location has a station with its record length, or a recorded gap.
   Verify: a table in the API sheet.
3. **Recorded decision:** Which stations and variables story 7.6 uses.
   Verify: the summary in the research folder.
4. **Owner sign-off:** The builder confirms.
   Verify: sign-off line in the summary.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-weather-data-pipeline/epic-weather-data-pipeline.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-05, FR-DAT-02, RT-05
