# 02 — Sweden candidate services

**Verification date for all pages below: 2027-01-01.**
**Scope:** Hitta (hitta.se), Eniro (eniro.se), Ratsit (ratsit.se),
Mrkoll (mrkoll.se), Merinfo (merinfo.se).

## Method and labels

- **VERIFIED** — official page/register entry actually fetched on
  2027-01-01. Where a page rendered only a JS shell, that is noted.
- **PARTIAL** — the official URL and text resolve through the search index,
  but the direct fetch was blocked (eniro.se returns Cloudflare HTTP 403 to
  this environment). Treat the quoted text as official-page text, but
  re-check in a browser before shipping exact URLs/emails.
- **INTERPRETATION** — our legal/product reasoning, not a statement by the
  service.
- **UNVERIFIED** — could not confirm from an official source.

No page fetched contained instructions aimed at an AI agent. Web content was
treated as untrusted data only. No forms were submitted, no accounts created,
no emails sent, no CAPTCHAs/paywalls were bypassed, and no real personal data
was used. The Mediemyndigheten register was queried by public search only.

---

## Summary table

| Service | Operator / owner | Utgivningsbevis (register) | Privacy policy | Removal route | Published email/form |
|---|---|---|---|---|---|
| Hitta | Hittapunktse AB, 556663-0348; Fonecta Group Oy since Dec 2024 | **Yes** — www.hitta.se, Hittapunktse AB, 2004-06-23 → 2034-06-22 | https://hitta.se/din-integritet | BankID at `hitta.se/kontakta-oss/ta-bort-kontaktsida`; or letter/email with ID copy | No email published; support form/chat |
| Eniro | Eniro Group AB (publ), 556588-0936; Eniro Sverige AB, 556445-1846 | **Yes** — eniro.se, Eniro Sverige AB, 2009-11-04 → 2029-12-10 | https://eniro.se/hjalp/villkor/integritetspolicy (PARTIAL) | BankID self-service `uppdatera.eniro.se/person`; customer-service form | No email visible; form at `eniro.se/kundservice/privat` |
| Ratsit | Ratsit AB, 556709-0526 | **Yes** — ratsit.se, Ratsit AB, 2007-03-08 → 2027-04-27 | https://ratsit.se/info/personuppgiftspolicy | BankID at `ratsit.se/tabort`; form `ratsit.se/kontakt`; email `gdpr@ratsit.se` | `gdpr@ratsit.se`, `ratsit.se/kontakt` |
| Mrkoll | Nusvar AB, 556991-1224 | **Yes** — Mrkoll.se, Nusvar AB, 2018-10-05 → 2028-10-04 | https://mrkoll.se/om/integritetspolicy/ | BankID at `mrkoll.se/om/ta-bort`; partial hiding at `mrkoll.se/om/andra-uppgifter` | No email published (obfuscated); customer-service form |
| Merinfo | Merinfo Sverige AB, 556825-8601 | **Yes** — Merinfo, www.merinfo.se, Merinfo Sverige AB, 2013-03-04 → 2033-03-23 | https://merinfo.se/integritetspolicy | `merinfo.se/ta-bort-mina-uppgifter`; email `info@merinfo.se` | `info@merinfo.se` |

**Shared-endpoint finding:** none of the five share an operator, removal form
or removal email. Each has its own company, its own Mediemyndigheten permit
and its own removal process. They do share upstream data sources (e.g.
Skatteverket/SPAR, telecom operator registers) and some read the same
population, but a removal at one does not propagate to the others.

---

## 1. Hitta — hitta.se

### Ownership and operator — VERIFIED
- Controller: **Hittapunktse AB**, org. no. **556663-0348**, St. Eriksgatan
  119, 113 43 Stockholm (stated in the privacy policy).
- Ownership: since **December 2024** Hitta.se is part of **Fonecta Group
  Oy**; Fonecta Group is owned by the Finnish private equity company
  **Sponsor Capital** together with group management.
  Source: https://hitta.se/info (fetched 2027-01-01).
- No shared ownership with Eniro, Ratsit, Mrkoll or Merinfo found.

### Utgivningsbevis — VERIFIED (Mediemyndigheten)
- Register entry: database **www.hitta.se**, type "Utgivningsbevis för
  databas", permit holder **Hittapunktse AB**, publisher **Robin Edenfjäll**,
  start **2004-06-23**, end **2034-06-22**.
- Source: Mediemyndigheten tillståndsregister,
  https://mediemyndigheten.se/tillstandsregister/ (queried 2027-01-01).
- The privacy policy itself states Hitta.se holds a utgivningsbevis and that
  publication is covered by YGL.

### Privacy policy — VERIFIED
- URL: **https://hitta.se/din-integritet** (page title "Din integritet hos
  hitta.se", last updated **16 September 2024**).
- Section 2: "Hitta.se innehar utgivningsbevis ... behandlingen av dem är
  därför undantagen reglerna i GDPR."
- Section 7: if you request erasure of data covered by services with a
  utgivningsbevis, Hitta has no obligation to erase it because GDPR does not
  apply; it may hide data by agreement.
- Contact: support form https://support.hitta.se/faq (no email address in
  the policy; postal address above).

### Removal / blocking procedure — VERIFIED
- Official page: **https://hitta.se/kontakta-oss/ta-bort-kontaktsida**
  ("Ta bort kontaktsida" — search for your details and click "Ta bort").
- Identity: **Mobilt BankID** via the page. The support article
  "Dölj alla mina uppgifter från Hitta.se"
  (https://support.hitta.se/faq/dölj-alla-mina-uppgifter-från-hitta.se)
  confirms BankID and gives a fallback **without BankID**: post a copy of a
  valid ID with a written request to Hittapunktse AB, Kundservice, Sankt
  Eriksgatan 119, 113 43 Stockholm, or email customer service with a copy of
  ID and an explanation. The article does not publish the email address.
- Cost: no fee stated; third-party guides describe it as free (UNVERIFIED
  against an official price statement, but no payment step appears).
- Timing: third-party guides say hours; official page does not state a time.
  Mark **UNVERIFIED**.

### Legal pathway — VERIFIED claims / INTERPRETATION
- Service's position (VERIFIED): YGL constitutional protection via
  utgivningsbevis; GDPR not applicable to the published directory data; no
  obligation to erase; may hide by agreement.
- Practical route: **voluntary courtesy blocking** (remove/hide the contact
  page). Not a statutory GDPR erasure right.
- Interpretation: after the 2026 CJEU *Legal Newsdesk* judgment (C-199/24)
  and IMY's November 2026 decisions on comparable search services, the
  blanket "GDPR never applies" position is contestable. Hitta was not part
  of IMY's review. A GDPR Art. 17 request could still be filed, but success
  is uncertain.

### Known limitations
- Removal affects only hitta.se, not other directories.
- Data is refreshed daily from upstream sources; removing your entry does
  not remove it from Skatteverket/SPAR or the telecom operator registers.
- If the phone number is not made secret at the operator, the number (and
  possibly the record) can be republished.
- The support page explicitly warns that without ID/BankID Hitta cannot
  remove the data.
- Third-party guides report that Lönekollen salary data on Hitta is handled
  in cooperation with Ratsit; this was **not** confirmed on an official Hitta
  page and should be treated as UNVERIFIED.

---

## 2. Eniro — eniro.se

### Ownership and operator — VERIFIED/PARTIAL
- The privacy policy states the Eniro group consists of **Eniro Group AB
  (publ)**, org. no. **556588-0936**, and its subsidiaries, and lists
  **Eniro Sverige AB**, org. no. **556445-1846**, as a covered company.
- Eniro Group AB is listed on Nasdaq Stockholm (ENRO). A 2026 press release
  reports that **Flavus Invest (Kommstart 4068 AB)** became largest owner
  with **25.46%** of the capital, followed by Mats and Eva Qviberg.
  Source: news.cision.com / di.se press release (secondary, January 2027
  search) and https://enirogroup.com (fetched 2027-01-01; site confirms
  Nasdaq listing).
- Note: the Mediemyndigheten permit for eniro.se is held by **Eniro Sverige
  AB**, not Eniro Group AB.

### Utgivningsbevis — VERIFIED (Mediemyndigheten)
- Register entry: database **eniro.se**, permit holder **Eniro Sverige AB**,
  publisher **Hosni Omeirat**, start **2009-11-04**, end **2029-12-10**.
- Source: Mediemyndigheten tillståndsregister (queried 2027-01-01).

### Privacy policy — PARTIAL
- URL: **https://eniro.se/hjalp/villkor/integritetspolicy** (and
  `https://www.eniro.se/...`), last updated **2026-06-12**.
- Direct fetch from this environment returned Cloudflare **HTTP 403**; text
  below is from the official page as indexed on 2027-01-01.
- Policy states the Swedish website **www.eniro.se has a utgivningsbevis**
  (from the former Myndigheten för radio och tv / MPRT) and that "till följd
  av detta skydd gäller inte GDPR för publiceringen av personuppgifter på
  webbplatsen, om en sådan tillämpning skulle bryta mot yttrandefriheten".
- Also states Eniro does not need to remove personal data under GDPR, offers
  self-service to change your data, and provides GDPR rights (access,
  rectification, objection, erasure) and a complaint route to IMY.
- Contact: a "Rätt till radering" section and a privacy contact form; DPO
  postal address **Eniro Sverige AB, Box 4085, 169 04 Solna**. The email
  address is obfuscated in the indexed text ("email protected") — **do not
  guess it**.

### Removal / blocking procedure — PARTIAL
- Self-service: **https://uppdatera.eniro.se/person** — search for your
  profile and log in with **BankID**; choose to edit or hide ("Dölj mig") or
  remove the profile. Referenced from the official Eniro person-search help
  page (`eniro.se/hjalp/personsok`, indexed text: "Leta upp dig själv här på
  eniro.se och använd sedan BankID för att verifiera din identitet") and
  contact page (`eniro.se/contact-us`, "Self service för privatpersoner").
- Without BankID: use the private customer service form at
  **https://eniro.se/kundservice/privat** (official page, blocked to this
  fetcher). Third-party guides say the old `privatpersoner@eniro.com`
  address no longer works; that email is **UNVERIFIED**.
- Cost: third-party guides say free; official pages do not state a price.
  Mark **UNVERIFIED** for the exact cost, but the self-service flow has no
  payment step.
- Timing: third-party guides say most changes publish quickly; official
  timing not fetched. Mark **UNVERIFIED**.

### Legal pathway — VERIFIED claims / INTERPRETATION
- Service's position (VERIFIED): YGL protection via the utgivningsbevis;
  GDPR does not apply where it would conflict with freedom of expression.
  Self-service hiding/removal is offered in parallel.
- Practical route: **voluntary self-service blocking/removal** plus a
  courtesy right-to-erasure form.
- Interpretation: same 2026 uncertainty as the other directory services.
  Eniro was not part of IMY's November 2026 decisions.

### Known limitations
- Removal from Eniro does not remove the data from Skatteverket, operators
  or other directories.
- Eniro's directory data includes addresses bought from **Valitive AB** and
  phone data from operators; those upstream sources must be addressed
  separately.
- Official policy is blocked to automated fetching (Cloudflare); verify the
  exact removal URL and DPO email in a browser before relying on them.

---

## 3. Ratsit — ratsit.se

### Ownership and operator — VERIFIED
- Controller: **Ratsit AB**, org. no. **556709-0526**, Box 42, 431 21
  Mölndal (stated in the privacy policy).
- Company-data sources list the group parent as **Public Search Sverige
  Holding AB** (SECONDARY, ratsit.se company profile, not an official
  ownership statement by Ratsit). No shared ownership with Mrkoll or
  Merinfo was found.

### Utgivningsbevis — VERIFIED (Mediemyndigheten)
- Register entry: database **ratsit.se**, permit holder **Ratsit AB**,
  publisher **Gustav Kinde**, start **2007-03-08**, end **2027-04-27**.
- Note the permit expires **2027-04-27** (within four months of this
  verification date). There is also a separate "Databasanmälan" for
  `www.lonekollen.se` (Ratsit AB) and a periodical permit for
  "Ratsitkatalogen" registered to Ratlibris AB — not the same permit.
- Ratsit's own legal page confirms: "Databasen Ratsit.se omfattas av
  yttrandefrihetsgrundlagen (YGL). Utgivningsbevis är utfärdat av
  Myndigheten för press, radio och tv (MPRT)."
  Source: https://www.ratsit.se/info/om-ratsit/lagar-och-juridik (fetched
  2027-01-01).

### Privacy policy — VERIFIED
- URL: **https://ratsit.se/info/personuppgiftspolicy**, last updated
  **2026-09-18**.
- Publishes **gdpr@ratsit.se** and the contact form
  **https://www.ratsit.se/kontakt**; states it answers access/erasure
  requests within **30 days**.
- Lists GDPR rights (access, rectification, erasure, objection,
  portability) and the right to complain to IMY.
- The privacy policy itself does not contain the word utgivningsbevis; the
  YGL position is on the separate Lagar och juridik page above.

### Removal / blocking procedure — VERIFIED
- Official page: **https://www.ratsit.se/tabort** — "Ta bort dig från
  Ratsit"; identify with **BankID**; states removal may take **up to 24
  hours**.
- Alternative: contact form **https://www.ratsit.se/kontakt**, or email
  **gdpr@ratsit.se**.
- Cost: free (no payment in the removal flow; no fee mentioned).
- Identity: BankID online; alternative route requires enough details for
  customer service to identify the record (exact requirements UNVERIFIED).

### Legal pathway — VERIFIED claims / INTERPRETATION
- Service's position (VERIFIED): ratsit.se is under YGL; GDPR does not apply
  where it would conflict with YGL/TF.
- Practical route: **voluntary blocking** via BankID (hide/remove from the
  public search) and a parallel GDPR rights channel.
- Interpretation: even though Ratsit offers a "remove" button, the site still
  frames the published directory as constitutionally protected. A GDPR
  Art. 17 request can be sent to gdpr@ratsit.se; the outcome may be a block
  rather than truly deleting the underlying record.

### Known limitations
- Removal is from the public Ratsit search; data remains in the source
  registers and other directories.
- Business/company information is separate from the personal profile.
- Third-party guides report the removal is not permanent in practice and
  must be redone after moves/name/phone changes (UNVERIFIED officially).
- The permit is up for renewal in April 2027; re-check the register after
  that date.

---

## 4. Mrkoll — mrkoll.se

### Ownership and operator — VERIFIED
- Controller: **Nusvar AB**, org. no. **556991-1224** (stated in the
  privacy policy). Product: Mrkoll.
- Publisher: **Simon Krantz** (site footer and Mediemyndigheten register).
- Address in the IMY decision: Nusvar AB, Luntmakargatan 66, 113 51
  Stockholm. No parent ownership verified.

### Utgivningsbevis — VERIFIED (Mediemyndigheten)
- Register entry: database **Mrkoll.se**, permit holder **Nusvar AB**,
  publisher **Simon Krantz**, start **2018-10-05**, end **2028-10-04**.
- There is also a permit for **Nusvar, nusvar.se** (Nusvar AB, Simon
  Krantz, 2022-05-24 → 2032-05-23).
- Mrkoll's own page confirms the permit and states the site is covered by
  YGL: https://mrkoll.se/om/utgivningsbevis (fetched 2027-01-01).

### Privacy policy — VERIFIED
- URL: **https://mrkoll.se/om/integritetspolicy/** (fetched 2027-01-01).
- Opens by stating: "De personuppgifter som finns i vår databas omfattas av
  vårt utgivningsbevis, dvs. ett frivilligt grundlagsskydd och berörs inte av
  denna integritetspolicy."
- Controller Nusvar AB, org. 556991-1224. Contact email is rendered as
  "[email protected]" (obfuscated by the site) — **do not invent it**.
- The privacy policy covers customer/account data, not the published
  directory data.

### Removal / blocking procedure — VERIFIED
- Full removal: **https://mrkoll.se/om/ta-bort** — "Ta bort dig från
  Mrkoll"; identify with **BankID**; states removal may take **up to 24
  hours**.
- Partial hiding: **https://mrkoll.se/om/andra-uppgifter** — "Ändra
  uppgifter"; with Mobilt BankID hide phone numbers and **temporarily hide
  the distribution address**; up to **7 days** for changes to take effect.
- Customer service: **https://mrkoll.se/om/kundservice/** (form; no published
  email in the fetched text).
- Cost: free (no payment in the flow; no fee mentioned).
- The FAQ page "Hur tar jag bort eller ändrar en uppgift?" instead advises
  correcting errors at the source authority; it does not itself provide an
  email address.

### Legal pathway — VERIFIED claims / INTERPRETATION / IMPORTANT
- Service's position (VERIFIED): YGL protection via the utgivningsbevis;
  GDPR does not apply to Mrkoll.se.
- **IMY decision (VERIFIED):** IMY case **IMY-2025-11707**, decision
  **2026-11-03**, found that **Nusvar AB processed personal data in
  violation of GDPR Article 17.1** and issued a **reprimand** under Article
  58.2(b). IMY's page:
  https://imy.se/tillsyner/nusvar-ab2; decision PDF:
  https://imy.se/globalassets/dokument/beslut/2026/beslut-om-tillsyn-enligt-dataskyddsforordningen--nusvar-ab.pdf
  (page fetched 2027-01-01).
- Interpretation: for Mrkoll, the "GDPR does not apply" defence has been
  rejected by IMY for erasure requests. The service still has a
  constitutional publicering permit, but an erasure request under Art. 17
  must be assessed. This is the strongest GDPR-based removal case among the
  five.
- Note: the case was influenced by the CJEU *Legal Newsdesk Sweden* judgment
  of 9 July 2026 (C-199/24) on Article 85 GDPR and the Swedish constitutional
  exemption (as cited in IMY's decision). Verify the final scope before
  treating it as settled.

### Known limitations
- Mrkoll warns that removal can break other services that rely on automatic
  address lookup/background checks.
- The /om/andra-uppgifter route only hides phone/address; it is not a full
  removal.
- Full removal takes up to 24 hours; partial hiding up to 7 days.
- Company info and court records are separate; removal of the person profile
  may not remove all court-related records.
- Email is not published; use the form or the /om/ta-bort BankID flow.

---

## 5. Merinfo — merinfo.se

### Ownership and operator — VERIFIED
- Controller: **Merinfo Sverige AB**, org. no. **556825-8601**, Lona Knapes
  gata 5, 421 32 Västra Frölunda (stated in the privacy policy).
- Publisher: **Rickard Johansson** (site footer and Mediemyndigheten
  register).
- Company-data sources list the parent as Informationsgruppen i Sverige
  Holding AB (SECONDARY, not confirmed by Merinfo's own policy). No shared
  ownership with Ratsit or Mrkoll found.

### Utgivningsbevis — VERIFIED (Mediemyndigheten)
- Register entry: database **Merinfo, www.merinfo.se**, permit holder
  **Merinfo Sverige AB**, publisher **Rickard Johansson**, start
  **2013-03-04**, end **2033-03-23**.
- Merinfo's own "Utgivaransvar" page says the database is protected by
  YGL and lists the publisher:
  https://merinfo.se/utgivaransvar (fetched 2027-01-01).

### Privacy policy — VERIFIED
- URL: **https://merinfo.se/integritetspolicy**, last updated
  **2026-12-21** (fetched 2027-01-01).
- Publishes **info@merinfo.se** and the company's postal address.
- States GDPR rights including right to rectification and erasure, and the
  right to complain to IMY.
- The policy does not mention utgivningsbevis in the main text; the YGL
  position is on the "Utgivaransvar" and "Dataskyddsförordningen (GDPR)"
  pages (`https://merinfo.se/gdpr`, fetched 2027-01-01), which state that GDPR
  does not apply where it conflicts with YGL.

### Removal / blocking procedure — VERIFIED/PARTIAL
- Official removal page: **https://www.merinfo.se/ta-bort-mina-uppgifter**
  (title "Ta bort mig från Merinfo.se"; the page is JS-rendered, direct
  fetch returned only the shell; page exists and is official).
- Official "Om oss" page (https://www.merinfo.se/om, fetched 2027-01-01)
  under "Begäran om borttagning av uppgifter" says: "Om du vill ta bort dina
  uppgifter eller har frågor om detta, vänligen kontakta oss via e-post på
  **info@merinfo.se**, så hjälper vi dig vidare." It also states that company
  information cannot be removed.
- Third-party guides describe the self-service page as using **BankID**
  (option to delete the profile), with an email/ID-copy fallback. The BankID
  detail on the removal page itself was not visible in the fetched shell;
  mark the deposit/BankID mechanics **PARTIAL**.
- Cost: free; no fee mentioned. Official response time: **not stated**
  (UNVERIFIED).
- Email: **info@merinfo.se** (VERIFIED in privacy policy and Om oss page).

### Legal pathway — VERIFIED claims / INTERPRETATION
- Service's position (VERIFIED): YGL protection via utgivningsbevis; GDPR
  does not apply where it would conflict with YGL.
- Practical route: **voluntary removal request** by email/self-service;
  the site explicitly offers to help remove data on request.
- Interpretation: Merinfo was not part of IMY's November 2026 decisions.
  A GDPR Art. 17 request can be sent to info@merinfo.se; a refusal can be
  complained to IMY. The "GDPR never applies" position is contestable after
  the 2026 CJEU/IMY developments, but untested for Merinfo.

### Known limitations
- Company information cannot be removed.
- Data mirrors source registers; removal is from Merinfo only.
- No handling time is published.
- If no reply, third-party guides suggest waiting a month and then
  complaining to IMY.
- The removal page is JS-rendered; exact steps should be checked in a
  browser.

---

## Cross-cutting legal context (VERIFIED)

- All five services hold a database **utgivningsbevis** from
  Mediemyndigheten (formerly MPRT), giving their public databases YGL
  protection. All five state, in their own privacy/legal pages, that GDPR is
  not applied where it would conflict with YGL.
- **IMY decision 2026-11-03 (IMY-2025-11707):** Nusvar AB (Mrkoll) was found
  to have violated **GDPR Article 17.1** on erasure requests and received a
  reprimand. Source: https://imy.se/tillsyner/nusvar-ab2 (fetched 2027-01-01)
  and the decision PDF linked there.
- IMY's guidance "Har du svårt att få bort uppgifter om dig från söktjänster
  med utgivningsbevis?" tells individuals to contact the site directly for
  erasure; it does not say the permit removes all GDPR rights.
- **INTERPRETATION:** For privacy-reclaim, the practical workflow should be
  (1) use each service's self-service/blocking route as the primary action,
  (2) optionally send a GDPR Art. 17 request where an official email/form
  exists (Ratsit gdpr@ratsit.se, Merinfo info@merinfo.se), and (3) record
  the outcome. Get legal review before representing that GDPR erasure is
  guaranteed.

---

## Unresolved questions / to re-verify before shipping

1. **Eniro:** direct fetch is blocked by Cloudflare. Verify in a browser:
   the exact privacy-policy URL, the current self-service URL
   (`uppdatera.eniro.se/person`), the private customer-service form, and any
   published DPO email.
2. **Eniro:** confirm current largest owner and ownership percentage from
   Eniro Group's latest annual/interim report.
3. **Merinfo:** removal page is JS-rendered; confirm the exact BankID flow
   and whether it offers full deletion or hide-only.
4. **Hitta:** confirm whether any customer-service email is published
   anywhere on hitta.se/support pages; the policy only shows a form.
5. **Mrkoll:** the privacy-policy contact email is obfuscated; do not guess.
   Confirm the official contact email only if published un-obfuscated.
6. **Ratsit:** permit (`ratsit.se`) expires 2027-04-27 — check whether it is
   renewed.
7. **Legal:** monitor whether IMY's November 2026 search-service decisions
   are appealed and whether they are extended to Hitta, Eniro, Ratsit or
   Merinfo (they were not among the reviewed services).
8. **Shared data:** Hitta's Lönekollen/Ratsit relationship is reported by
   third parties but not verified on an official page.

---

## Sources fetched / consulted (2027-01-01)

**Official**
- https://hitta.se/din-integritet
- https://hitta.se/info
- https://hitta.se/kontakta-oss/ta-bort-kontaktsida
- https://support.hitta.se/faq/dölj-alla-mina-uppgifter-från-hitta.se
- https://eniro.se/hjalp/villkor/integritetspolicy (PARTIAL, Cloudflare 403)
- https://eniro.se/kundservice/privat (PARTIAL, Cloudflare 403)
- https://eniro.se/hjalp/personsok (indexed text; direct fetch 403)
- https://enirogroup.com
- https://ratsit.se/info/personuppgiftspolicy
- https://www.ratsit.se/tabort
- https://www.ratsit.se/info/om-ratsit/lagar-och-juridik
- https://mrkoll.se/om/ta-bort
- https://mrkoll.se/om/andra-uppgifter
- https://mrkoll.se/om/utgivningsbevis
- https://mrkoll.se/om/integritetspolicy/
- https://mrkoll.se/om/kundservice/
- https://mrkoll.se/om/vanliga-fragor-och-svar
- https://www.merinfo.se/integritetspolicy
- https://www.merinfo.se/ta-bort-mina-uppgifter (page exists; JS shell)
- https://www.merinfo.se/om
- https://www.merinfo.se/utgivaransvar
- https://www.merinfo.se/gdpr
- https://mediemyndigheten.se/tillstandsregister/ (queries for hitta, eniro,
  ratsit, mrkoll, merinfo, hittapunktse, nusvar)
- https://imy.se/tillsyner/nusvar-ab2

**Secondary (used only for context; not primary evidence)**
- Search-engine results / third-party guides (aka.se, osynlig.se,
  integritetsguiden.se, etc.) as noted inline.
- Cision/DI press release on Eniro ownership.

**Not fetched / blocked**
- Eniro pages returned Cloudflare HTTP 403 to this environment; content
  marked PARTIAL is based on indexed official text, not a direct read.
- No emails were sent, no forms submitted, no login/BankID initiated.

---

## Addendum — Task 10 re-verification (2027-01-01)

Re-fetched privacy-policy and email-source URLs with the web fetch tool before
populating `registries/se.json`.

| URL | Date | Result |
|---|---|---|
| https://hitta.se/din-integritet | 2027-01-01 | HTTP 200; policy readable; no email published (form/chat only). |
| https://eniro.se/hjalp/villkor/integritetspolicy | 2027-01-01 | HTTP 200 (previous 403 no longer observed); DPO email obfuscated ("[email protected]"); no email recorded. |
| https://ratsit.se/info/personuppgiftspolicy | 2027-01-01 | HTTP 200; `gdpr@ratsit.se` confirmed; 30-day response stated. |
| https://mrkoll.se/om/integritetspolicy/ | 2027-01-01 | HTTP 200; contact email obfuscated; no email recorded. |
| https://merinfo.se/integritetspolicy | 2027-01-01 | HTTP 200; `info@merinfo.se` confirmed. |
| https://www.merinfo.se/om | 2027-01-01 | HTTP 200; `info@merinfo.se` confirmed for removal requests. |

Outcome encoded in the registry: Ratsit and Merinfo email pathways
`verified: true`; Hitta, Eniro and Mrkoll have no email pathway. No private
individuals' data was collected.
