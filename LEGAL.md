# Legal framework notes

**Verification date for the research behind this file: 2027-01-01.**
**This is not legal advice.** It records legal material for the product design
and does not resolve individual fact patterns. Laws, decisions and
certificates change; re-verify sources before relying on them.

Facts and reasoning are kept separate using the labels from `research/05`:

- **VERIFIED** — directly supported by the fetched official text.
- **INTERPRETATION** — our application of the sources to the product design,
  not a statement of law or legal advice.
- **UNVERIFIED** — not confirmed from an authoritative source.

Translations of Swedish and Danish text are working translations, not official
translations. Full evidence, quotes and fetch logs are in
`research/05-legal-framework.md`; per-service evidence is in
`research/02-sweden-services.md`, `research/03-denmark-services.md` and
`research/04-us-services.md` (all verified 2027-01-01).

## 1. GDPR (Regulation (EU) 2016/679)

Primary source: EUR-Lex consolidated text,
<https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679>
(fetched 2027-01-01).

- **VERIFIED — Art. 12(3):** the controller must respond without undue delay
  and in any event **within one month of receipt**, extendable by **two
  further months** where necessary given complexity or number of requests;
  the extension must be notified with reasons within one month.
- **VERIFIED — Art. 12(4):** if the controller does not act, it must give a
  reasoned response within one month and inform the data subject of the right
  to complain to a supervisory authority and seek a judicial remedy.
- **VERIFIED — Art. 12(5):** responses are free of charge; a fee or refusal is
  possible only for manifestly unfounded or excessive (notably repetitive)
  requests, and the controller bears the burden of showing this.
- **VERIFIED — Art. 12(6):** where the controller has **reasonable doubts**
  about identity, it may request only the **additional information necessary**
  to confirm identity.
- **VERIFIED — Art. 17(1):** right to erasure without undue delay on six
  grounds: data no longer necessary; consent withdrawn; objection under
  Art. 21(1) with no overriding legitimate grounds or objection under
  Art. 21(2); unlawful processing; legal obligation to erase; data collected
  for information-society services under Art. 8(1).
- **VERIFIED — Art. 17(2):** a controller that made data public and must erase
  it must take reasonable steps, including technical measures, to inform other
  controllers.
- **VERIFIED — Art. 17(3) exceptions:** erasure does not apply where
  processing is necessary for **(a)** freedom of expression and information;
  **(b)** compliance with a legal obligation, performance of a public-interest
  task or official authority; **(c)** public-health public interest;
  **(d)** archiving, scientific/historical research or statistical purposes
  under Art. 89(1); or **(e)** the establishment, exercise or defence of legal
  claims.
- **VERIFIED — Art. 21(2)–(3):** direct-marketing objection is absolute: once
  made, the data must no longer be processed for direct marketing (including
  related profiling). **Art. 21(1)** allows a general objection to processing
  based on Art. 6(1)(e)/(f), subject to the controller showing compelling
  legitimate grounds. **Art. 21(4)** requires the right to be brought to the
  data subject's attention clearly and separately.
- **VERIFIED — Art. 85(1)–(2):** Member States must reconcile data protection
  with freedom of expression, including journalistic purposes, and may provide
  exemptions where necessary for journalistic, academic, artistic or literary
  purposes.
- **VERIFIED — Art. 5(1)(c):** data minimisation — personal data must be
  adequate, relevant and limited to what is necessary for the purposes.
- **VERIFIED — Art. 16:** right to rectification and completion.
- **VERIFIED — Art. 77/79/82:** right to complain to a supervisory authority,
  to a judicial remedy and to compensation.

## 2. Sweden — utgivningsbevis and the GDPR interface

### 2.1 What an utgivningsbevis is

- **VERIFIED.** The Swedish Freedom of Expression Act (Yttrandefrihetsgrundlag,
  SFS 1991:1469) applies to certain databases; Chapter 1, section 4, first
  paragraph, point 1(d) applies it to a database operated by someone with an
  utgivningsbevis under 5 §. Chapter 1, 5 § sets the conditions (including a
  responsible publisher and Swedish origin); 6 § provides that a certificate
  is valid for **ten years**, may be renewed and may be revoked.
  Source: Riksdagen, Yttrandefrihetsgrundlag (1991:1469),
  <https://riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/yttrandefrihetsgrundlag-19911469_sfs-1991-1469>
  (fetched 2027-01-01).
- **VERIFIED.** Mediemyndigheten describes the certificate as a voluntary
  application giving a website/database constitutional protection, valid for
  ten years and renewable; the authority may not assess content or purpose.
  A certificate does not authorise publishing anything unlawful.
  Sources: Mediemyndigheten, "Utgivningsbevis och databaser",
  <https://mediemyndigheten.se/ansokan-och-registrering/utgivningsbevis-och-databaser>;
  "Personuppgifter på internet",
  <https://mediemyndigheten.se/ansokan-och-registrering/regelverk/personuppgifter-pa-natet/>
  (fetched 2027-01-01).

### 2.2 The exemption provision

- **VERIFIED.** The relevant provision is **1 kap. 7 §** of lag (2018:218)
  med kompletterande bestämmelser till EU:s dataskyddsförordning. Its first
  paragraph is a conflict rule (the GDPR and the Act do not apply to the
  extent they would conflict with the Freedom of the Press Act or the Freedom
  of Expression Act). Its second paragraph disapplies certain articles for
  processing **for journalistic purposes** or for academic, artistic or
  literary creation. It is **not** an unconditional exemption for every
  certificate holder.
  Source: Riksdagen, Lag (2018:218),
  <https://riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2018218-med-kompletterande-bestammelser_sfs-2018-218>
  (fetched 2027-01-01).
- **VERIFIED.** 3 kap. 10 § of the same Act allows processing of a
  personnummer or coordination number without consent only where clearly
  justified by the purpose, secure identification or another notable reason.

### 2.3 CJEU C‑199/24 (9 July 2026) and IMY's 3 November 2026 decisions

- **VERIFIED.** In **Case C‑199/24** (judgment of **9 July 2026**), the Court
  ruled that Article 85(1) precludes Member States from adopting GDPR
  exemptions for purposes other than journalistic, academic, artistic or
  literary purposes; that remedies in Chapter VIII remain protected; and that
  making criminal-conviction documents available online **for payment** is not
  processing for journalistic purposes unless it involves editing or
  adaptation, or at least an editorial policy, journalistic ethical rules and
  factual verification.
  Source: EUR-Lex, Case C‑199/24,
  <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62024CJ0199>
  (fetched 2027-01-01); IMY news of 9 July 2026,
  <https://imy.se/nyheter/dom-fran-eu-domstolen-om-soktjanst-med-utgivningsbevis/>
  (fetched 2027-01-01).
- **VERIFIED.** On **3 November 2026**, IMY announced that four search
  services with voluntary certificates must apply the GDPR. It issued
  reprimands against Legal Newsdesk Sweden AB (Lexbase) and Fuplex AB
  (Krimfup) concerning Article 10 (criminal-offence data) and reprimands
  against **Nusvar AB (MrKoll)** and Upplysning Checknode AB (Upplysning)
  concerning the right to erasure under **Article 17**. IMY found that the
  Swedish exemptions go further than EU law allows and that the services are
  not conducted for journalistic purposes.
  Sources: IMY, "Söktjänster behandlar personuppgifter på otillåtet sätt",
  3 November 2026 (updated 4 November 2026),
  <https://imy.se/nyheter/soktjanster-behandlar-personuppgifter-pa-otillatet-satt>;
  IMY, "IMY:s granskningar av söktjänster är avslutade", updated 6 November
  2026,
  <https://imy.se/privatperson/dataskydd/imys-granskningar-av-soktjanster-ar-avslutade>
  (fetched 2027-01-01).
- **NOT FINAL — appeal status UNVERIFIED.** The 3 November 2026 decisions are
  **regulatory decisions, not final judgments**: they are appealable, and
  whether they have been appealed is **unconfirmed** as of 2027-01-01; the
  final court position is unresolved. IMY's Q&A says companies may appeal and,
  if they do, have two months to comply after the court process ends if the
  orders stand. The available decisions on 2027-01-01 were therefore not final.
  (research/05 §2.3, "UNVERIFIED / residual risk".)
- **VERIFIED.** Mediemyndigheten's updated guidance after the judgment states
  that a certificate **does not in itself decide** whether the GDPR applies;
  it must be assessed case by case. The authority cannot delete personal data
  or require a company to do so.
  Source: Mediemyndigheten, "Personuppgifter på internet" (updated after July
  2026), <https://mediemyndigheten.se/ansokan-och-registrering/regelverk/personuppgifter-pa-natet/>
  (fetched 2027-01-01).
- **VERIFIED.** IMY's consumer guidance says a person who wants data removed
  must contact the controller directly; the controller must respond within
  one month under Article 12.
  Source: IMY, "Har du svårt att få bort uppgifter om dig från söktjänster
  med utgivningsbevis?", last updated 3 November 2026,
  <https://imy.se/privatperson/dataskydd/vi-guidar-dig/utgivningsbevis>
  (fetched 2027-01-01).
- **VERIFIED (narrow constitutional remedy).** The YGL damages chapter is
  limited to abuses of freedom of expression (9 kap. 1 §); it is tied to
  freedom-of-expression offences, not to a general data-protection claim.
  Where the GDPR applies, Article 82 is the compensation route. No general
  statutory correction right in the YGL was found (UNVERIFIED).
- **INTERPRETATION.** The practical rule is no longer "certificate means
  exempt". GDPR is the default rule; an exemption is an exception depending on
  whether the specific processing is genuinely journalistic (or academic,
  artistic or literary) and consistent with Article 85 and the CJEU judgment.
  A certificate remains relevant evidence of constitutional protection but is
  not determinative. IMY's 2026 decisions **name MrKoll (Nusvar AB)**; the
  other four services are not named in those decisions.

## 3. Denmark — databeskyttelsesloven and media rules

- **VERIFIED.** The current Danish supplement is Lovbekendtgørelse nr. 289 af
  8. marts 2024 (databeskyttelsesloven).
  Source: Retsinformation, <https://retsinformation.dk/eli/lta/2024/289> and
  <https://retsinformation.dk/eli/lta/2024/289/pdf>; Datatilsynet,
  <https://www.datatilsynet.dk/regler-og-vejledning> (fetched 2027-01-01).
- **VERIFIED — § 3, stk. 8 (journalistic exemption):** the Act and GDPR
  Chapters II–VII and IX do not apply to processing that otherwise takes
  place **exclusively for journalistic purposes**; Articles 28 and 32 still
  apply. (It is § 3, stk. 8 — not § 13.)
- **VERIFIED — § 3, stk. 4 (media databases):** the Act and the GDPR do not
  apply to processing covered by the Act on Mass Media Information Databases
  (lov om massemediers informationsdatabaser). Datatilsynet explains that a
  "redaktionel informationsdatabase" must be notified to Datatilsynet and an
  "offentligt tilgængelig informationsdatabase" to both Pressenævnet and
  Datatilsynet; a properly notified database falls under that separate Act's
  rules on deletion/rectification and complaints to Pressenævnet.
  Source: Retsinformation, LBK nr 289 af 08/03/2024, § 3; Datatilsynet,
  "Medier, kreditoplysninger og registre",
  <https://www.datatilsynet.dk/regler-og-vejledning/medier-kreditoplysninger-og-registre>
  (fetched 2027-01-01).
- **VERIFIED.** Datatilsynet's deletion guidance distinguishes real deletion
  from a "soft delete" that only removes the user-facing link; in a soft
  delete "der er ikke tale om en reel sletning". Deletion from backups should
  occur where technically possible.
  Source: <https://www.datatilsynet.dk/regler-og-vejledning/behandlingssikkerhed/sletning>
  (fetched 2027-01-01).
- **VERIFIED.** For publicly available registers, processing is typically
  lawful under the legitimate-interests balance, so an objection succeeds
  only with "helt særlige grunde" (very special grounds); incorrect data from
  a public register should first be corrected with the authority responsible.
- **VERIFIED.** Datatilsynet confirms the Article 17 grounds, third-party
  notification, and that direct-marketing objections stop marketing use
  immediately; the Danish Marketing Act § 10 contains an email spam
  prohibition enforced by Forbrugerombudsmanden (not Datatilsynet).
- **INTERPRETATION.** Denmark has no Swedish-style utgivningsbevis. The
  threshold question for a Danish directory/search database is whether it is
  notified under the Mass Media Information Databases Act. A database is not
  exempt merely because it is media-related.

## 4. United States

### 4.1 No comprehensive federal statute

- **VERIFIED (negative finding).** No enacted comprehensive federal consumer
  privacy statute was found in the official records retrieved. Congress.gov
  results on 2027-01-01 showed proposals in the 119th Congress, including
  S.4211 and S.5594, as **introduced bills rather than enacted law**. CRS
  R45746 states that a comprehensive federal digital-privacy law does not
  currently exist.
  Sources: <https://www.congress.gov/bill/119th-congress/senate-bill/4211>,
  <https://www.congress.gov/bill/119th-congress/senate-bill/5594>,
  <https://crsreports.congress.gov/product/pdf/R/R45746> (identified
  2027-01-01).
- **INTERPRETATION.** US removal work is state-law by state-law and
  sector-law by sector-law; there is no federal "delete my data" right that
  applies across the board.

### 4.2 California — CCPA/CPRA

Current statute: California Consumer Privacy Act of 2018, effective 1 January
2027,
<https://cppa.ca.gov/regulations/pdf/20270101_ccpa_statute.pdf> (fetched
2027-01-01).

- **VERIFIED — thresholds (§ 1798.140(d)):** a "business" must meet one of
  three thresholds: annual gross revenues above the CPI-adjusted amount (for
  2027: **$28,488,750**), or annually buying/selling/sharing personal
  information of **100,000 or more consumers or households**, or deriving
  **50% or more** of annual revenue from selling or sharing personal
  information. Source: CalPrivacy, "Updated Monetary Thresholds in CCPA",
  <https://cppa.ca.gov/regulations/cpi_adjustment.html> (fetched 2027-01-01).
- **VERIFIED — § 1798.105(a):** right to request deletion of personal
  information collected from or about the consumer.
- **VERIFIED — § 1798.105(c)(1)–(3):** the business must delete, notify
  service providers/contractors and (where applicable) third parties; a
  business that obtained data from another source may comply by retaining a
  record of the request and the minimum data necessary to keep the
  information deleted; a confidential deletion-request record is allowed to
  prevent sale or comply with law.
- **VERIFIED — § 1798.105(d) exceptions:** no compliance required if
  reasonably necessary to retain data to (1) complete a transaction/contract
  or provide a requested good or service or warranty/recall; (2) ensure
  security and integrity proportionately; (3) debug and repair errors;
  (4) exercise free speech or another legal right; (5) comply with the
  California Electronic Communications Privacy Act; (6) conduct public or
  peer-reviewed research under conditions; (7) use data solely internally in
  a way reasonably aligned with consumer expectations and compatible with
  the context; or (8) comply with a legal obligation.
- **VERIFIED — § 1798.106:** separate right to **correct** inaccurate personal
  information; not a deletion right.

### 4.3 Data broker registration and the Delete Act / DROP

Current law: Data Broker Registry / Delete Act, effective 1 January 2027,
<https://cppa.ca.gov/regulations/pdf/data_broker_reg_delete_act_statute_eff_20270101.pdf>
(fetched 2027-01-01).

- **VERIFIED — § 1798.99.80(c):** "data broker" means a business that
  knowingly collects and sells to third parties the personal information of
  a consumer with whom the business does not have a direct relationship (with
  exclusions for FCRA, GLBA, Insurance Information and Privacy Protection Act
  and certain HIPAA-exempt processing).
- **VERIFIED — § 1798.99.82(a):** annual registration with CalPrivacy on or
  before 31 January following each year in which the business meets the
  definition, with a fee and required disclosures.
- **VERIFIED — SB 362 history:** enacted as SB 362 (Becker), Chapter 709,
  approved 10 October 2023; the current 1 January 2027 compilation requires
  access every 30 days and processing within 30 days.
  Source: <https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202320240SB362>
  (fetched 2027-01-01).
- **VERIFIED — DROP (§ 1798.99.86):** a single verifiable request can ask
  every data broker to delete the consumer's personal information. From
  1 August 2026, data brokers must access DROP at least once every 30 days
  and process deletion requests within 30 days; if a broker cannot verify a
  request it must treat it as an opt-out of sale/sharing under § 1798.120.
  Deletion remains subject to § 1798.105(d), § 1798.145 and § 1798.146.
  CalPrivacy's DROP page says DROP is live, available to California residents
  from 1 January 2026, covers "over 600 registered data brokers", and may take
  up to 90 days to show a status update.
  Sources: <https://privacy.ca.gov/drop/>;
  <https://cppa.ca.gov/data_broker_registry/>;
  <https://privacy.ca.gov/data-brokers/> (fetched 2027-01-01).
- **INTERPRETATION.** DROP applies to registered data brokers and does not
  erase data from non-covered entities or from every source. The registry is
  a list of covered, active brokers, not proof that every possible broker is
  regulated. A consumer's separate CCPA deletion request still has to go to a
  covered business that is not a "data broker".

### 4.4 Other state comprehensive privacy laws (examples)

- **VERIFIED for Virginia; official sources identified for the other examples.**
  States with comprehensive consumer privacy statutes in force by 2027
  include, non-exhaustively: **Virginia** (Code of Virginia § 59.1-575 et
  seq.; scope: at least 100,000 consumers, or 25,000 consumers plus over 50%
  of gross revenue from selling personal data,
  <https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-576/>),
  **Colorado** (C.R.S. § 6-1-1301 et seq.), **Connecticut** (Conn. Gen. Stat.
  § 42-515 et seq.), **Texas** (Tex. Bus. & Com. Code § 541.001 et seq.),
  **Utah** (Utah Code § 13-61-101 et seq.) and **Oregon** (ORS 646A.560 et
  seq.). The official statute links for the last five are listed in
  `research/05-legal-framework.md` §4.4 with the 2027-01-01 verification
  date.
- **INTERPRETATION.** State coverage is not uniform: thresholds, entity
  exemptions (HIPAA, FCRA, GLBA, nonprofit, small business) and the
  availability of a right to delete differ.

### 4.5 Identity verification in California

- **VERIFIED — CCPA Regulations § 7060(b):** a business must **not** require
  identity verification for opt-out-of-sale/sharing, limit, or
  opt-out-of-ADMT requests; it may ask only for information necessary to
  complete the request and the request must not be burdensome (the example
  says a business may ask for a name but shall not require a photo with a
  driver's licence).
- **VERIFIED — § 7060(c)–(d):** match the information provided against
  information already held before requesting more; avoid requesting
  additional information and avoid sensitive categories unless necessary;
  delete new verification data as soon as practical.
- **VERIFIED — § 7062(d):** a deletion or correction request may require a
  "reasonable or reasonably high degree of certainty" depending on the
  sensitivity of the information and risk of harm.
  Source: CalPrivacy CCPA Regulations, effective 29 October 2026,
  <https://cppa.ca.gov/regulations/pdf/ccpa_regs_coic.pdf> (fetched
  2027-01-01).

## 5. Identity verification and data minimisation

- **VERIFIED (GDPR):** Article 12(6) permits additional identity information
  only on **reasonable doubt**; Article 5(1)(c) requires data minimisation;
  Article 87 and Sweden's 3 kap. 10 § restrict national identification-number
  use to cases clearly justified by the purpose or secure identification.
- **INTERPRETATION.** Article 12(6) is a power to resolve genuine doubt, not a
  general right to demand a national ID number. A privacy-first tool should
  use minimal, purpose-specific matching data and escalate only where there
  is a specific reason to doubt identity.
- **Practical rule (INTERPRETATION, research/05 §5.3):** use the
  lowest-friction verification consistent with the risk; offer a route to
  provide additional data only if the controller says it has a reasonable
  doubt; never make personnummer/CPR/SSN a mandatory field in a generic
  template. US opt-out requests should not require verification at all.

## 6. Concept distinctions

| Concept | What it means | Source |
|---|---|---|
| **Deletion / erasure** | Controller erases personal data and stops processing it, subject to legal exceptions | GDPR Art. 17(1), 17(3); CCPA § 1798.105; Danish rules — **VERIFIED** |
| **Suppression** | Retaining a limited record to prevent future contact, sale or re-use, rather than erasing everything; not a GDPR statutory term | CCPA § 1798.105(c)(2)–(3); DROP opt-out fallback § 1798.99.86(c)(1)(B); **VERIFIED** as to CCPA, **INTERPRETATION** as to the industry label |
| **Delisting** | Removing a link from a search engine's results without deleting the source page | CJEU C‑131/12 Google Spain paras. 82, 88; EDPB Guidelines 5/2019 — **VERIFIED** |
| **Correction / rectification** | Correcting inaccurate or completing incomplete data | GDPR Art. 16; CCPA § 1798.106; Danish "berigtigelse" — **VERIFIED** |
| **Marketing opt-out** | Objection that stops use for direct marketing; immediate effect under GDPR | GDPR Art. 21(2)–(3); Danish Datatilsynet guidance — **VERIFIED** |

- **VERIFIED — delisting vs deletion.** Google Spain (C‑131/12, 13 May 2014,
  para. 88) holds that a search engine must remove links even where the
  information remains on the publisher's page. Source:
  <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62012CJ0131>
  (fetched 2027-01-01). EDPB Guidelines 5/2019 call this the right to request
  delisting; IMY's guidance (updated 13 November 2026,
  <https://imy.se/privatperson/dataskydd/vi-guidar-dig/soktraffar>) says
  deleting a link does not remove the source page and delisting applies to
  the EU/EEA versions of the search engine.
- **INTERPRETATION.** Removal from the broker's database, removal from a
  search index, and correction of the underlying record are separate
  workflows.
- **VERIFIED — deletion vs suppression.** CCPA § 1798.105(c)(2) lets a
  business that obtained data from another source retain a record of the
  deletion request and the minimum data necessary to keep the information
  deleted; this is suppression in substance. Under GDPR there is no general
  "suppression" right (Article 18 restriction and Article 21 objection are
  different mechanisms).
- **INTERPRETATION.** Deletion, correction and marketing opt-out are
  different legal objects; sending a "delete" request when the user only
  wants marketing stopped can produce the wrong response and lose the
  stronger right.

## 7. How the CLI templates reflect this

- **Sweden (SE):** polite, voluntary removal request first; references
  GDPR Article 17 **conditionally** ("i den mån GDPR är tillämplig") with an
  Article 12.3 one-month response request. The MrKoll variant may cite the
  IMY 3 November 2026 decisions factually as information about the legal
  situation. No overclaiming: the tool does not claim a certificate holder is
  automatically covered or exempt.
- **Denmark (DK):** Article 17 erasure request with a conditional Article 21(2)
  direct-marketing objection, Article 12.3 deadline, and a statement that the
  user will use the official secure verification procedure (e.g. MitID)
  rather than sending ID documents by email.
- **United States (US):** voluntary opt-out/suppression request with a
  **conditional** CCPA § 1798.105 deletion request ("If your company is a CCPA
  business..."). **No GDPR language is used for US services.**
- Templates never include personnummer/CPR/SSN/ID-document fields. Strong-ID
  routes (Krak signed PDF + ID copy, BankID/MitID portals) are guided manual
  actions; the CLI never submits ID documents.

## 8. Limitations and open questions

1. **IMY's November 2026 decisions are not final.** They are appealable;
   whether they have been appealed is unconfirmed as of 2027-01-01. The final
   court position is unresolved.
2. Whether a particular Swedish certificate-holding database is genuinely
   journalistic remains a case-by-case assessment after C‑199/24. The tool
   does not use a blanket "certificate = exempt" rule.
3. The Swedish statute (1 kap. 7 §) still has broad wording; any future
   legislative amendment was not verified.
4. Danish coverage requires checking whether a specific database is notified
   under the Mass Media Information Databases Act.
5. US state privacy coverage changes frequently; the six-state list is
   illustrative, not exhaustive.
6. The absence of a comprehensive federal US privacy law was checked through
   official search results, not by reading every pending or enacted bill; it
   should be re-verified before any release making a federal-law claim.
7. Removal is not guaranteed: many services only suppress or hide listings,
   and data can reappear from public records (SPAR, CVR, US public records).
8. `sent` means the user's SMTP server accepted the message, not delivery,
   not compliance.
9. **Nothing in this repository is legal advice.** For individual cases,
   consult a qualified lawyer or the relevant supervisory authority (IMY,
   Datatilsynet, CalPrivacy or the state attorney general).
