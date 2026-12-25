# EU CRA Annex VII Technical Documentation & Art. 14 Runbook — InetConnector.com / ComputeMesh

- **Regulation:** Regulation (EU) 2024/2847 (Cyber Resilience Act), Art. 13, Art. 14, Annex I, II, V, VII; EU AI Act (EU) 2024/1689 Art. 50; EU PLD (EU) 2024/2853.
- **Manufacturer:** InetConnector.com — Herbert Daniel Frede, Bismarckstraße 6, 97209 Veitshöchheim, Germany.
- **Security Contact (RFC 9116):** `security@inetconnector.com` (`https://inetconnector.com/.well-known/security.txt`).

## Minimal Legal Support Periods (Art. 13(8) Sentence 2 CRA)
- **ComputeMesh Desktop (Win x64), Linux Runtime & Android (`v1.2.x`):** **12 months (`2027-12`)** — justified by rapid AI-inference runtime & OS release lifecycles (llama.cpp / CUDA / Android API cadence).
- **ComputeMesh Cloud API & Marketplace:** Active subscription/contract term (continuous rolling security maintenance).
- **ComputeMesh NodeOS (`ISO / IMG.XZ`):** Provided strictly as a **free, non-commercial open-source community image** (Recital 18 / Art. 2(5) CRA) with published CycloneDX 1.6 SBOM, GPL written source offer (`github.com/inetconnector/ComputeMesh`), and best-effort updates until `2027-12`.

## Art. 14 Reporting Process (Active since 11 September 2026)
- **≤ 24h:** Early warning to BSI / ENISA Single Reporting Platform for actively exploited vulnerabilities or severe security incidents.
- **≤ 72h:** Formal notification with impact assessment & mitigations.
- **≤ 14d (patch) / ≤ 1 month (incident):** Final report + OpenVEX (`/security/vex.json`) + CSAF 2.0 (`/.well-known/csaf/provider-metadata.json`) + advisory on `/security/advisories/`.
