# Answers to clarification questions

Q-01: RetailOne exposes a REST API, but the in-checkout latency budget for an
external call is only ~150 ms and store WAN links are variable. Assume offers are
pre-computed and cached at the store/edge; the POS reads a local offer cache
synchronously and reports redemption asynchronously.

Q-02: Roughly 70% reads (balance and offer lookups), 30% writes (earn/burn).
Channel mix ~60% in-store POS, ~40% app/web. Peak is Black Friday week and the
pre-Christmas Saturdays.

Q-03: RTO 4 hours, RPO 15 minutes for customer-facing services. Back-office
reporting can tolerate RTO 24 hours.

Q-07: Pilot = 30 stores in Poland, mobile app + POS earn/burn + a basic rewards
catalog, plus the web portal. Real-time personalization can follow after the
pilot; segment-based offers are acceptable for the pilot.

Q-06: Indicative budget is in the €3.5-4.5M range for the pilot plus the first
year of operations. Multi-country rollout is funded separately in 2027.

Q-08: GDPR only for the pilot; payment card data is out of scope (no PCI-DSS).
Azure in an EU region (West/North Europe) is acceptable and data must remain in
the EU.

Q-09: We will name an integration owner per system. SAP Commerce Cloud and
Salesforce Marketing Cloud test environments are available from month 2;
SAP S/4HANA will be read-only access to product/pricing.

Q-10: The points engine must be fully configurable by NordMart marketing staff
from launch - marketing autonomy is a primary objective.

Q-04: Support 8x5 during the pilot, moving to 24x7 for the first year after
launch. Severity-1 response target 1 hour.
