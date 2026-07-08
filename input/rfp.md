# Request for Proposal — Customer Loyalty & Engagement Platform

**Client:** NordMart Retail Group (fictional)
**RFP Reference:** NMRG-2026-014
**Issued:** 2026-06-01   **Proposals due:** 2026-07-20

## 1. Background and Objectives

NordMart Retail Group operates 210 grocery and convenience stores across three
countries and a growing e-commerce channel. Our current loyalty program runs on
a legacy on-premise system that cannot support real-time offers, is expensive to
change, and has no mobile presence. We are seeking a partner to design and
deliver a new **omnichannel Customer Loyalty & Engagement Platform** to replace it.

The primary business objective is to increase repeat-purchase rate and average
basket size by delivering personalized, real-time offers across web, mobile app,
in-store point-of-sale, and email. The platform must go live for a pilot in the
Polish market before the 2026 holiday season.

## 2. Scope of Work

The selected vendor will be responsible for the end-to-end solution:

- 2.1 A customer-facing **mobile application** (iOS and Android) with digital
  loyalty card, personalized offers, points balance, and a rewards catalog.
- 2.2 A **web portal** with the same core capabilities for customers who do not
  use the app.
- 2.3 A **loyalty rules and points engine** that awards, expires, and redeems
  points according to configurable business rules maintained by NordMart staff.
- 2.4 A **real-time personalization / offers service** that selects offers per
  customer based on purchase history and segment.
- 2.5 **Integrations** with our existing systems (see Section 5).
- 2.6 A **back-office console** for marketing staff to define campaigns,
  segments, and rewards, and to view reporting dashboards.
- 2.7 Migration of approximately **4.2 million existing loyalty member records**
  and their historical points balances from the legacy system.

## 3. Functional Requirements

- FR-1 Customers can enrol, view points balance, and redeem rewards from mobile,
  web, and in-store POS.
- FR-2 The points engine must support configurable earn/burn rules, tiered
  membership levels (Standard, Silver, Gold), and time-limited bonus campaigns.
- FR-3 Marketing staff can create and schedule targeted campaigns without vendor
  involvement.
- FR-4 The personalization service must return an offer decision to the POS
  within the checkout flow.
- FR-5 The platform must support multi-language (Polish, Swedish, English) and
  multi-currency operation.
- FR-6 Reporting dashboards must show enrolment, redemption, and campaign
  performance, exportable to CSV.

## 4. Non-Functional Requirements

- NFR-1 The system must support at least **8,000 loyalty transactions per minute**
  at peak (holiday season), scaling to double that within two years.
- NFR-2 Personalization decisions returned to POS must complete within **200 ms**
  at the 95th percentile.
- NFR-3 Target availability is **99.9%** for customer-facing services.
- NFR-4 All customer personal data must be handled in compliance with **GDPR**;
  the client operates in the EU.
- NFR-5 The solution should be **cloud-based**; NordMart has a corporate
  preference for Microsoft Azure but is open to alternatives with justification.
- NFR-6 Disaster recovery: the client expects recovery from a regional outage,
  but specific RTO/RPO targets have not yet been defined.

## 5. Integration Requirements

- 5.1 **Point-of-Sale (POS):** 210 stores running an existing POS from vendor
  "RetailOne". Integration method is assumed to be REST but has not been confirmed.
- 5.2 **E-commerce platform:** existing SAP Commerce Cloud storefront.
- 5.3 **CRM / marketing:** Salesforce Marketing Cloud for email and customer data.
- 5.4 **ERP:** SAP S/4HANA for product and pricing master data.
- 5.5 A single customer identity must be shared across all channels.

## 6. Constraints

- 6.1 The pilot must launch in Poland **before the 2026 holiday season**
  (target: mid-November 2026). Full multi-country rollout is expected in 2027.
- 6.2 NordMart's internal IT team is small; the vendor is expected to own
  operations for at least the first 12 months and provide knowledge transfer.
- 6.3 The client has an indicative budget expectation but has not disclosed a
  figure; proposals should present effort and cost transparently.
- 6.4 Data residency: customer data for EU customers must remain within the EU.

## 7. Commercial and Delivery Expectations

- 7.1 Proposals must include a work-breakdown structure with effort estimates.
- 7.2 Proposals must include a proposed team composition and delivery timeline.
- 7.3 Warranty and support terms should be described, including SLAs.
- 7.4 Vendors should describe their approach to quality, testing, and security.

## 8. Evaluation Criteria

Proposals will be evaluated on solution fit to requirements, delivery approach
and realism, team strength, security and compliance approach, and total cost of
ownership.
