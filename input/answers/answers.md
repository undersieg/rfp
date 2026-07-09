# Answers to clarification questions — All-In-One Platform RFP

Fill your answer on the line after each `Q-xx:` (or on the following lines).
Leave a question blank to proceed on a stated assumption — but note that any
**unanswered P1** question becomes an explicit assumption in
`output/00_open_assumptions.md` and the estimate/architecture will proceed on it.
When done, run `/resume`.

---

## Theme 1 — Scope & MVP

Q-01: (P1) Can you share the product backlog / user-story list behind "MVP = 90% of the backlog"?
The MVP backlog should be provided as a prioritized list of epics and user stories grouped by Users, Clients, Backoffice, integrations, reporting, security, and migration dependencies. For estimation purposes, the MVP should include only functionality required for the first production launch and exclude advanced optimization, automation, and non-critical reporting. Minimal MVP scope should cover core user registration/login, profile access, product or benefit visibility, basic ordering or wallet-related flows, client/company administration, backoffice user management, basic configuration, operational search, and basic reporting; advanced self-service, campaign management, and complex workflow automation can be deferred. "Least complex" Phase 1 customers are standard customers with one country, one business unit, standard products, limited customization, no bespoke pricing, no complex approval chain, no special legal setup, and no legacy migration dependency for go-live.

Q-02: (P2) What is explicitly OUT of MVP scope (the remaining 10% → Continuous Improvement)?
Out of MVP scope should be advanced analytics, advanced marketing automation, non-critical reports, complex customer variants, full historical migration, nice-to-have UX improvements, and integrations not required for the first launch. These items should be moved to a Continuous Improvement backlog.

Q-03: (P2) Is the 2023-04-01 start firm, and is "Launch Q1 2024" a go-live or feature-complete milestone?
The start date should be treated as indicative until contract signature, team onboarding, environment access, and discovery are completed. "Launch" should mean production go-live after UAT, security validation, operational readiness, and business sign-off. A separate feature-complete milestone should happen before go-live.

## Theme 2 — Integrations & System Landscape

Q-04: (P1) Interface specs / API docs / protocol / sandbox access for the 14 named systems?
Interface documentation and sandbox access should be provided during discovery or Sprint 0. Each integration should include API documentation, authentication method, data model, error handling, rate limits, test data, sandbox URL, ownership contact, and SLA. Missing documentation should be treated as an integration risk and estimated with a buffer.

Q-05: (P1) Authoritative system-of-record per entity (user, company, card, benefit, transaction)?
The recommended model is single ownership per entity. Identity/user authentication should be mastered by Connect/ERC. CRM/client account data should be mastered by Salesforce or the existing client master system. Card, payment and transaction data should remain mastered by CMO/PPS/Comcard. Product/benefit catalog data should be mastered by the relevant product platform such as EDG/E-Code/SAXO. All-in-One should store only orchestration data, read models, user preferences, audit data, and workflow state unless explicitly agreed otherwise. All-in-One should follow a hybrid approach: it does not replace master systems but keeps its own database for portal-specific data, cached read models, workflow state, audit trail, permissions, configuration, and integration status.

Q-06: (P1) "My [Global App]" tech stack + web-frame embedding contract (auth/session/versioning)?
The integration should be defined as a secure embedded web or micro-frontend model with clear rules for authentication, session handling, routing, error handling, versioning, browser compatibility, deployment ownership, and release coordination. If the stack is not yet confirmed, the estimate should assume an integration discovery task and technical spike.

Q-07: (P1) Connect/ERC identity protocol (OIDC/SAML?) and how social/HR logins (Personio) federate?
The preferred target should be OIDC/OAuth2 with PKCE for modern web and mobile compatibility. SAML can be supported if required by existing enterprise systems. MFA, session policies, password rules, and federation should remain owned by the identity provider. Personio or HR-based provisioning should be integrated through API, SCIM, batch import, or another agreed provisioning mechanism.

## Theme 3 — Volumes & Non-Functional Targets

Q-08: (P1) Expected volumes — peak concurrent users, transactions/day, orders/loads, launch + 3-yr growth?
Exact volumes should be confirmed by the client. For architecture, the platform should be designed to scale horizontally and support separate sizing for MVP, year-one growth, and three-year target load. The estimate should include assumptions for peak concurrent users, transactions per day, orders per day, logins per day, number of clients, number of employees, and expected growth.

Q-09: (P1) Availability/uptime target, RTO, RPO, backup/retention policy?
A reasonable baseline is 99.9% availability for production business-critical components, with higher availability considered if required contractually. RTO and RPO should be defined per business capability. A practical starting assumption is RTO up to 4 hours and RPO up to 1 hour for critical services, with automated backups, tested restore procedures, monitoring, alerting, and documented retention policies.

Q-10: (P2) Does the <1s max-response apply to all requests or specific ones, and at what percentile/load?
The requirement should apply to normal interactive user-facing operations under agreed load, measured at p95 or p90 depending on SLA definition. It should exclude long-running reports, batch jobs, external provider delays, file exports, and degraded third-party dependencies unless explicitly stated otherwise.

## Theme 4 — Security & Compliance

Q-11: (P1) Does All-in-One ever process cardholder data (PAN), or is that delegated to CMO/PPS — PCI scope?
The safest assumption is that All-in-One does not store PAN, CVV, or sensitive cardholder data. Card/payment processing should remain delegated to PCI-compliant systems such as CMO/PPS/Comcard. All-in-One should use tokens, masked card references, or non-sensitive identifiers only. PCI scope should be formally confirmed during security discovery.

Q-12: (P2) Which certifications/regimes — ISO 27001? GDPR obligations, EU data residency, DPA/DPO?
GDPR compliance should be mandatory. Data should be hosted in an approved EU region unless the client confirms otherwise. ISO 27001-aligned controls should be applied for security governance, access management, logging, incident management, and supplier management. DPA/DPO involvement should be included for personal data processing, retention, and cross-system data flows.

## Theme 5 — Data & Migration (Phase 2)

Q-13: (P2) Phase-2 migration: legacy data volumes, quality, mapping, acceptable cutover/downtime window?
Migration should be handled as a separate Phase 2 workstream. The scope should define which active records, historical records, documents, balances, transactions, users, clients, products, and configuration need to be migrated. Data profiling, mapping, cleansing, reconciliation, dry runs, rollback strategy, and acceptable downtime must be agreed before implementation.

Q-14: (P2) Access to legacy-system SMEs/documentation (FMER/UMER on unsupported tech)?
The client should provide access to legacy SMEs, system owners, database/API documentation, sample exports, interface contracts, business rules, and test environments. If documentation is incomplete, the project should include reverse-engineering, workshops, and additional contingency.

## Theme 6 — Hosting & Platform

Q-15: (P2) All new components on Azure PaaS, or any on DXC Private Cloud? Latency budget between them?
The preferred model is to host all new All-in-One components on Azure PaaS. Existing systems may remain on DXC Private Cloud or other platforms. Connectivity, latency, firewall rules, private endpoints, VPN/ExpressRoute, and monitoring across environments must be agreed. Any cross-cloud dependency should be included in performance and availability design.

## Theme 7 — Commercial, Team & Run

Q-16: (P2) Support/run model post-launch — 24/7 tiers, response SLAs, handover vs managed run?
The recommended model is hypercare after go-live, followed by a standard run model with clear L1/L2/L3 ownership. Critical incidents can be covered 24/7, while standard incidents and service requests can follow business-hours support unless the client requires otherwise. SLAs, escalation paths, runbooks, monitoring, and handover responsibilities should be defined before go-live.

Q-17: (P3) Are the mandated tool licences client-provided, and who hosts/operates Matomo?
The recommended assumption is that mandated enterprise tools such as Contentful, Matomo Premium, Checkmarx, Azure DevOps, Jira, and Confluence are client-provided or reimbursed by the client. Matomo should preferably be hosted and operated in the client's approved cloud environment, with implementation support from the delivery team if needed.

Q-18: (P3) Client-side resources / RACI (PO, SMEs, access provisioning, HR data via Personio) and timeline?
The client should provide a Product Owner, business SMEs, integration owners, security/compliance contacts, legal/tax representatives, data owners, environment/access administrators, and acceptance testers. RACI should be agreed during discovery, including decision authority, response times, approval process, and escalation paths.



1. What is the final prioritized MVP backlog and which items are explicitly out of scope for Phase 1? MVP at least one benefit system integrated.
2. What defines "least complex" clients/users for Phase 1? Those that are rely on only one benefit system.
3. Which system is the master for client, user, benefit, wallet, card, order, invoice, and payment data? ERONE
4. Which APIs already exist for CMO, PPS, EDG, SAXO, InfoBip, Salesforce, E-Code Distribution, Maps, and Personio? API available but no integration provided so far.
5. What are the expected volumes: clients, users, orders, loads, card operations, voucher redemptions, messages, and reports? 1000 users, one benefit per week per user.
6. Does the 1-second response target apply to all pages, all API responses, or selected user-facing interactions? Yes
7. What are the exact authentication and SSO requirements across user portal, client portal, backend, mobile web frames, and existing identity provider? Company IDP supporting SAML
8. What is the required role and permission model for clients, employees, internal customer service, sales, marketing, and administrators? Only admin and user role.
9. What are the exact German tax/legal rules for benefit configuration, switching redemption methods, load timing, expiration, and accumulation? EU regulations to be followed.
10. What data must be migrated from UMER, FMER, ERONE, and other systems? MVP ENRONE only, later all info synced.
11. What historical data must remain available to clients and users after migration? Full audit table, might be accesible after some time.
12. What are the required SLAs, support hours, incident response times, and handover acceptance criteria? 99,5 SLA 15 rps avrg, 30 rps max
13. Is Salesforce synchronization in MVP, Phase 2, or later? Phase 2
14. Is Contentful already licensed/configured for the German business unit? Yes
15. Are Figma design system assets already available and binding? No
16. How should Jira and Azure DevOps responsibilities be split during delivery? Client responsibility
17. What accessibility standard must be met, e.g. WCAG version and level? All
18. What languages are required for MVP and future countries/business units? En, GE, Pl
19. What reporting and analytics are mandatory for MVP versus later phases? Audit log.
20. What are the non-negotiable legal contract constraints: liability, exit period, invoicing, NDA, and commitment duration?
- Ktory system bedzie masterem dla danych klienta, uzytkownika, benefitu, portfela, zamowienia, faktury i karty?
    - ERONE
- Jak dokladnie przepisy "Sachbezug" ograniczaja wybor i zmiane redemption method przez pracownika?
    - jest to ograniczenie czasowe
- Czy saldo benefitow online ma byc akumulowane podobnie jak City Card, czy nadal dziala miesieczny voucher?
    - akumulowane
- Jakie funkcje musza byc natywne w aplikacji mobilnej, a jakie moga byc web frame?
    - dane usera nie natywnie, rozliczenia natywnie
- Jak wygladaja docelowe role i uprawnienia po stronie klienta?
    - powinny wynikać z profilu usera, są dwie role admin i user
- Jakie przypadki klientow sa "least complex" w fazie 1?
    - pojedynczy benefit
- Jakie dane i procesy z FMER, ERONE, UMER i MeinVoucher beda migrowane, a jakie tylko integrowane?
    - docelowo wszystkie dane migrowane
- Jakie SLA i RTO/RPO obowiazuja dla portali oraz backendu?
    - SLA 99,5% 15 rps avg 30 rps peak
- Czy Matomo, Contentful i Application Insights sa juz skonfigurowane dla niemieckiej organizacji, czy wymagaja osobnego setupu?
    - skonfigurowane
- Jak ma wygladac zgodnosc z data privacy, retention i consent management?
    - zgodne z regulacjami europejskimi
- Kto odpowiada za zapewnienie delivery pipeline?
    - Klient
- W jakiej formie klient przyjmie pracę?
    - jako pełne repozytorium kodu, z historią, pokrywające kod produkcyjny, infrastruktórę i testy
 