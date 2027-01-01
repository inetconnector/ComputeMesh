# CRA technical documentation and Article 14 runbook

This runbook covers ComputeMesh. It is an operational starting point for the
manufacturer. Product classification, support periods and assessment results
require a documented decision for each product and version. The legal basis is
[Regulation (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).
The security contact is `security@inetconnector.com`.

## Support and technical documentation

Article 13(8) generally requires at least five years of support unless the
expected use is shorter. Record the expected use, reasons, start and end dates,
and affected versions for each product. A rapid release cadence alone does
not establish a shorter period. Assess NodeOS commercial distribution and
open-source status separately. Do not assume an exemption from its label.
The responsible manufacturer must approve the assessment and publish the
applicable support end dates. Preserve security updates as required by
Article 13(9). Keep the risk assessment, architecture, SBOM, security tests,
update policy and conformity assessment in the technical documentation.

## Article 14 reporting

The duty applies from 11 September 2026 to in-scope products. The manufacturer
reports actively exploited vulnerabilities and severe incidents affecting
product security via the [Single Reporting Platform](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
to the competent coordinating CSIRT and ENISA. Determine the competent CSIRT
under Article 14(7). Confirm account access and a deputy with the operator.
No account access or submission is established by this document.

1. Log the time of awareness in UTC, source, affected products and versions,
   evidence, owner and classification decision. Escalate promptly to the
   manufacturer’s security lead and deputy. Record uncertainty and reassess it.
2. Submit an early warning without undue delay and within 24 hours of awareness.
   Include known affected Member States where applicable. For an incident,
   include whether unlawful or malicious acts are suspected.
3. Submit the vulnerability or incident notification without undue delay and
   within 72 hours of awareness unless the relevant information was already
   provided. Include available product and event details, impact, measures
   taken and actions users can take. Record the submission receipt securely.
4. For an exploited vulnerability, submit the final report no later than 14 days
   after a corrective or mitigating measure is available. Include severity,
   impact, available information on malicious actors and the correction.
   For a severe incident, submit the final report within one month after the
   incident notification. Include severity, impact, likely cause and measures.
   The law allows information already provided to be reused. Respond to requests
   for intermediate reports and retain the evidence and timestamps.
5. Inform affected users without undue delay, including mitigation steps where
   appropriate. Review any public advisory or VEX for the exact product and
   vulnerability. Record the communication and follow up on remediation.

## Local deadline exercise

The following examples use fictional timestamps. They exercise the deadline
calculator only. They do not prove operator availability, classification,
platform access or a real submission. Run both scenarios from the repository
root and compare the calculated dates with the inputs.

```text
python -m tools.release.cra_reporting_deadlines docs/examples/cra-reporting/exploited-vulnerability.json --as-of 2027-03-01T00:00:00Z
python -m tools.release.cra_reporting_deadlines docs/examples/cra-reporting/severe-incident.json --as-of 2027-03-01T00:00:00Z
python -m pytest tools/release/tests/test_cra_reporting_deadlines.py -q
```

For a real event, keep the input and output in an approved restricted incident
system. The calculator uses UTC and calendar months. Verify the legal deadline
and actual submission evidence independently. It sends nothing externally.
Record an operator-led exercise with named primary and backup, access check,
timed escalation, draft notification and user communication. Preserve the
receipt and lessons learned in the restricted incident record.
