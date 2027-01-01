# 03 — Denmark candidate services

**Verification date for all pages below: 2027-01-01.**
**Scope:** krak.dk, degulesider.dk, 118.dk, paqle.dk/paqle.com, proff.dk.

## Method and labels

- **VERIFIED** — page/text actually fetched on 2027-01-01 (directly or via a
  text-extraction proxy when noted).
- **PARTIAL** — official URL resolved through the search index, but the
  direct fetch was blocked (Krak/DGS return Cloudflare HTTP 403 to this
  environment) or the page is JS-rendered and returned only its shell.
  Treat content as official-page text but re-check in a browser before
  shipping URLs/emails.
- **INTERPRETATION** — our legal/product reasoning, not a statement by the
  service.
- **UNVERIFIED** — could not confirm from an official source.

No page fetched contained instructions aimed at an AI agent. Web content was
treated as untrusted data only. No forms were submitted, no accounts created,
no emails sent, no CAPTCHAs bypassed, and no real personal data was used.

---

## Summary table

| Service | Controller / owner | Official privacy URL | Removal route | Shared Eniro endpoint? |
|---|---|---|---|---|
| Krak (krak.dk) | Krak A/S, CVR 18936984; Eniro Group AB (SE 556588-0936) | https://www.krak.dk/hjaelp/vilkaar/privatlivspolitik | MitID self-service `opdater.krak.dk/person`; signed RTBF PDF to `Privacy@krak.dk` | Yes |
| De Gule Sider (degulesider.dk) | Same: Krak A/S, CVR 18936984; Eniro Group | https://www.degulesider.dk/hjaelp/vilkaar/privatlivspolitik | MitID self-service via kundeservice page; same Eniro controller/DPO | Yes |
| 118.dk | Nuuday A/S, CVR 40075291 (TDC Group) | none active — site closed | **Service closed** (site closed 28 Feb 2026) | No (TDC, not Eniro) |
| Paqle (paqle.dk / paqle.com) | Paqle ApS, CVR 36710306; 100% Unifiers ApS | https://www.paqle.dk/about/privacy-policy | `gdpr@paqle.com` (email request; editorial "errors" process) | No |
| Proff (proff.dk) | Proff ApS, CVR 38445006; Enento Group Plc (FI) | https://www.proff.dk/info/integritetspolicy/ | `proff@proff.dk` (email; GDPR erasure request) | No (Enento, not Eniro) |

---

## 1. Krak — krak.dk

### Ownership and operator — VERIFIED/PARTIAL
- Controller: **Krak A/S, CVR 18936984** (stated in the privacy policy).
- Parent group: **Eniro Group AB**, Swedish org. no. **556588-0936**, plus
  its subsidiaries. The policy states Krak A/S is the Eniro group company
  covered by it.
- Source: https://www.krak.dk/hjaelp/vilkaar/privatlivspolitik
  (PARTIAL: official page indexed with full text on 2027-01-01; direct
  fetch got Cloudflare HTTP 403).

### Privacy policy — PARTIAL
- https://www.krak.dk/hjaelp/vilkaar/privatlivspolitik ("Vilkår for
  privatlivspolitik | krak.dk"; titled "Eniros privatlivspolitik").
- Contact in policy: DPO **Mats Svensson**, email
  **dataprotectionoffice@krak.dk**; postal Eniro Sverige AB, Box 4085,
  169 04 Solna, Sweden. [PARTIAL, same source]
- Note: a third-party guide mentions `personuppgiftsombud@eniro.com` in an
  FAQ; that address was not confirmed on an official page and should be
  treated as **UNVERIFIED/possibly outdated**.

### Removal / "skjul" / "fjern" procedure — VERIFIED (text)
Free for private individuals. Two documented routes:

1. **Self-service with MitID** — https://opdater.krak.dk/person
   - "Her kan du se, redigere eller fjerne personlige oplysninger, der
     vises om dig på Krak. Tjenesten er gratis."
   - Steps: find your name, log in with MitID, edit/remove; plus SMS
     one-time code to the registered phone (per krak.dk FAQ).
   - Also referenced at https://www.krak.dk/hjaelp/personsoeg and
     https://www.krak.dk/kundeservice/private.
   - **This route cannot be automated by privacy-reclaim** (requires the
     data subject's own MitID + phone). The CLI should present it as an
     instruction, not attempt it.
2. **Manual "right to be forgotten" form** —
   https://static5.eniro.com/rfi/RTBF_DK.pdf
   - Title: "Rekvisition til bestilling af sletning (jf. retten til at
     blive glemt)". Fetched via text proxy on 2027-01-01 (PDF published
     date shown: 2025-07-08).
   - Cite GDPR Art. 17; send signed form + **copy of ID (driver's licence
     or passport)** to:
     `Krak A/S, Vesterbrogade 149, 1620 København V, Att.: Dataansvarlig`
     or email **Privacy@krak.dk**.
   - Fields: first/last name, address, postcode/city, phone, other phones,
     email, company CVR no., date, signature. **No CPR-number field.**
   - Stated handling time: 3–5 weekdays. Former/current advertisers'
     data is excluded from this deletion request.
   - **Caveat for privacy-reclaim:** this route requires the user's
     signature and a copy of government ID. We must not collect or
     transmit ID documents. Flag as high-sensitivity; do not automate.
3. Telecom-operator route: the subscriber can ask their telecom operator
   to stop supplying number data; Krak says updates can take weeks to
   propagate. [VERIFIED, krak.dk FAQ]

### Legal pathway — VERIFIED + INTERPRETATION
- **Verified (from policy):** subscriber name/number/address data is
  processed on the basis of **consent, GDPR Art. 6(1)(a)**, and collected
  under **§ 31 of the Danish Electronic Communications Act
  (teleloven)**; records are deleted on request or when the operator
  stops supplying data. Self-service identity data is processed under
  **Art. 6(1)(f)** (legitimate interest in verification).
- **Verified (law):** Teleloven LBK nr. 681 of 16 June 2025, § 31(1)
  requires telecom providers to supply number data to anyone who asks;
  § 31(4) lets a subscriber demand that their number data not be
  disclosed in directory services. (https://www.retsinformation.dk/eli/lta/2025/681)
- **Verified (law):** the general GDPR + Danish *databeskyttelsesloven*
  apply; arts. 15–17 and 21 rights can be asserted against Krak as
  controller. The *databeskyttelsesloven* media/journalism exemptions
  (§ 3(4)-(8)) only apply to databases notified under *lov om
  massemediers informationsdatabaser* (see below).
- **INTERPRETATION:** a telephone directory is not a notified media
  database; the journalistic exemption should **not** apply to Krak.
  Standard GDPR erasure/objection/consent-withdrawal rights apply.
  A withdrawal of consent under Art. 7(3) and an Art. 17 request are the
  strongest levers; Art. 21 objection is secondary.
- **Legal-change watch:** a 2025 telecom-policy amendment would replace
  opt-out with active **opt-in consent** for directory data, with the
  draft stating effect from **1 January 2027**. As of 2027-01-01 the
  consolidated text fetched still has the opt-out § 31(4); final
  enactment/effect could not be confirmed. Marked **UNVERIFIED/planned**.
  If effective, the subscriber-data basis shifts, but Krak's own
  removal routes still apply.

### Known limitations — VERIFIED/PARTIAL
- Source data is supplied by telecom operators (and CVR for companies);
  a request to Krak alone may be overwritten when the operator sends a
  fresh file, unless the operator also suppresses the number.
- Policy says updates from some telecom operators are not daily; changes
  can take weeks.
- Advertiser/customer records are explicitly out of scope of the RTBF
  form.
- Self-service needs MitID + registered phone (no unattended automation).
- Shared controller with De Gule Sider (see shared-endpoint findings).

---

## 2. De Gule Sider — degulesider.dk

### Ownership and operator — VERIFIED/PARTIAL
- **Same controller as Krak: Krak A/S, CVR 18936984**, part of **Eniro
  Group AB (556588-0936)**. The De Gule Sider privacy policy is the same
  "Eniros privatlivspolitik" and names only Krak A/S as the covered
  Danish entity.
- The general terms on degulesider.dk are explicitly "Almindelige
  betingelser for brug af tjenester ejet af Krak A/S".
- Sources: https://www.degulesider.dk/hjaelp/vilkaar/privatlivspolitik,
  https://www.degulesider.dk/hjaelp/vilkaar/almindelige-betingelser
  (PARTIAL; direct fetch blocked with HTTP 403).

### Privacy policy — PARTIAL
- https://www.degulesider.dk/hjaelp/vilkaar/privatlivspolitik
- Identical text to Krak, including the **same DPO email
  dataprotectionoffice@krak.dk** and the same Eniro Sweden postal
  address.

### Removal procedure — PARTIAL/VERIFIED
- Self-service: degulesider FAQ says private individuals use
  "vores Selvbetjening" with MitID (plus SMS code) to "ændre eller
  slette dine oplysninger". Entry point:
  https://www.degulesider.dk/kundeservice/private ; the FAQ is
  https://www.degulesider.dk/hjaelp/personsoeg.
- No De Gule Sider-branded PDF form was found. Because the controller
  and policy are the same, the Eniro/Krak RTBF form
  https://static5.eniro.com/rfi/RTBF_DK.pdf (which names Krak A/S) is the
  likely shared manual route; that it is accepted for the De Gule Sider
  brand is **INTERPRETATION**, not explicitly stated on the DGS page.
- Telefonoperator route is the same as Krak (request operator suppression).

### Legal pathway and limitations
- Same as Krak: GDPR + databeskyttelsesloven; policy claims consent for
  subscriber data; Teleloven § 31(4) opt-out via telecom operator.
  No media-database exemption is apparent [INTERPRETATION].
- Same limitations: operator-sourced data may reappear, updates lag,
  MitID required, advertiser data excluded.
- Policy text on the DGS page still refers to "krak.dk" throughout
  (copy-paste), so wording cannot be used as evidence of a distinct
  processing arrangement.

---

## 3. 118.dk

### Ownership and operator — VERIFIED (via official press release/index)
- Operator: **Nuuday A/S, CVR 40075291**, Teglholmsgade 1, Copenhagen,
  part of the TDC group (TDC Brands). DPO: dpo@nuuday.dk.
- 118.dk was the Danish number-information service; Nuuday was the
  supply-obligation provider until the obligation was removed in
  October 2022.
- Source: TDC Brands press release of 5 Dec 2025,
  https://via.ritzau.dk/pressemeddelelse/14704410/nummeroplysningstjenesten-118-lukkes-den-1-januar-2026
  and https://www.tdcbrands.dk/en/privacy-and-terms.

### Current status — VERIFIED/PARTIAL: CLOSED
- 118 telephone service closed **1 January 2026**; the website 118.dk
  closed **28 February 2026** (Nuuday press release).
- The 118.dk homepage now displays only **"118.dk er lukket"**
  (observed in search-indexed official page on 2027-01-01; direct fetch
  timed out).
- **Conclusion: 118.dk is unsuitable as a live removal target.** There is
  no active privacy policy, removal form, or self-service to target.
- Historical data role: 118/TDC 118 acted as the exhaustive directory
  ("udtømmende nummerfortegnelse") and a number-data register owner for
  distributors; Geomatic names "TDC 118" as a data controller for number
  lookup data. Its removal route is no longer via 118.dk.
- Recommended replacement path: go through the user's **telecom
  operator** (number suppression) and the surviving directories
  (**Krak / De Gule Sider**). Do not invent a 118 contact.

---

## 4. Paqle — paqle.dk (email domain paqle.com)

Paqle is **not a classic phone directory**. It is a database of news and
facts about companies and "medieomtalte personer" (people mentioned in
media): profiles with name, age, address, title, email, phone, education,
roles, social links, article links, photo. Relevant as a people-search
data broker, but with a media/editorial angle.

### Ownership and operator — VERIFIED/PARTIAL
- Entity: **Paqle ApS (site also styles itself Paqle A/S), CVR 36710306**.
- Current owner per CVR data: **Unifiers ApS, 100% since 30 August 2024**.
  Paqle's own company page (https://www.paqle.dk/p/paqle-aps/722825)
  shows Unifiers ApS as 100% owner and address Midtager 29, 2605
  Brøndby.
- The Paqle "about/gdpr" page still says the company "ejes af stifter
  Jacob Meibom, nøglemedarbejdere og Innovationsmiljøet Borean" —
  **outdated** relative to current CVR ownership.
- Privacy policy gives address Fruebjergvej 3, 2100 København Ø; CVR
  mirrors give Midtager 29, 2605 Brøndby. Use email for contact; do not
  rely on the old address.
- Ultimate owners (CVR-derived, third-party mirrors): Jacob Peder Meibom
  and others. Not verified directly at virk.dk by this worker.

### Privacy policy — PARTIAL (JS-rendered)
- https://www.paqle.dk/about/privacy-policy
  ("OPLYSNINGER OM PAQLE A/S' BEHANDLING AF PERSONOPLYSNINGER").
- Controller contact: **gdpr@paqle.com** (also in the policy).
- FAQ: https://www.paqle.dk/about/gdpr
- Note: direct fetch returned only the site navigation (JS-rendered);
  full policy text was read from the search index on 2027-01-01.
- paqle.com was not reachable from this environment (transport error);
  only the email domain `paqle.com` is confirmed.

### Removal procedure — VERIFIED (policy/FAQ text)
- **No self-service deletion** for the person database. FAQ: "Data kan
  ikke slettes af brugeren selv, men du kan bede om sletning af fejl,
  hvilket efterkommes som led i en redaktionel proces for
  kvalitetssikring. Henvendelse bedes rettet til gdpr@paqle.com."
- Email **gdpr@paqle.com** for access/rectification/erasure/restriction
  requests under the policy. Free. No CPR number requested.
- This is an **editorial corrections process**, which may be narrower
  than a full GDPR Art. 17 erasure. Expect pushback on people still
  mentioned in media.

### Legal pathway — VERIFIED + INTERPRETATION
- **Verified (policy):** ordinary published data processed under
  **GDPR Art. 6(1)(f) + databeskyttelsesloven § 6**; legitimate interest
  is running a public database of already-public "stamoplysninger" for
  the public, media, and businesses. Sources: online media, CVR, OIS,
  social media, open web.
- **Verified (official lists):** Paqle appears in Datatilsynet's list of
  notified **redaktionelle informationsdatabaser** as the name of a
  system notified by **TV 2 Fyn** (j.nr. 2022-821-0118). That is its
  processor/tool role for media; the media entity is the controller.
  Paqle itself states it can act as **databehandler** for media covered
  by *lov om massemediers informationsdatabaser*.
- **Verified (law):** *lov om massemediers informationsdatabaser* +
  databeskyttelsesloven § 3(4)-(8) can exclude GDPR/DBL for notified
  databases used for journalistic purposes. Notification must be to
  Datatilsynet (editorial databases) or to both Pressenævnet and
  Datatilsynet (publicly accessible databases). Datatilsynet states the
  § 3(8) journalism exemption cannot be used for databases not properly
  notified.
- **UNVERIFIED:** whether Paqle's own public profile database is a
  notified *offentligt tilgængelig informationsdatabase*. It did not
  appear in the Pressenævnet public-database list retrieved on
  2027-01-01 (the list is long and may not be exhaustive), and Paqle's
  own privacy policy asserts GDPR applies. If it is/becomes a notified
  public media database, GDPR erasure rights do not apply and the route
  is media-database law (rectification/deletion of private matters,
  Pressenævnet complaint) instead.
- **INTERPRETATION:** proceed under GDPR with `gdpr@paqle.com`, citing
  Art. 17 erasure and Art. 21 objection; ask explicitly whether the
  profile is part of a notified public information database. Flag that
  Paqle may respond that deletion is an editorial matter.

### Limitations
- Data is aggregated from public web/media and may reappear.
- Editorial policy may only fix "errors", not remove accurate profiles.
- Cannot be automated; email-only.
- Media clients may keep copies outside Paqle's control.
- Ownership/address details on Paqle's own "about" page are stale.

---

## 5. Proff — proff.dk

### Ownership and operator — VERIFIED
- **Proff ApS, CVR 38445006**; wholly owned subsidiary of **Enento Group
  Plc, Finland** (Elielinaukio 5 B, 00100 Helsinki).
- Not part of Eniro. The Norwegian sister company **Proff AS** (Oslo) is
  also part of Enento Group; Proff.no lists **Eniro** only as a data
  source for phone/address data.
- Sources: https://www.proff.dk/info/integritetspolicy/,
  https://www.proff.dk/info/privacy-notice-business/,
  https://www.proff.dk/info/cookies/ (all fetched 2027-01-01).

### Privacy policy — VERIFIED
- Main: https://www.proff.dk/info/integritetspolicy/
- Relevant notice for published persons:
  https://www.proff.dk/info/privacy-notice-business/
- Contact: **proff@proff.dk**; Enento DPO **dpo@enento.com**; postal
  Proff ApS, c/o Azets Insight A/S, Lyskær 3C, 2, 2730 Herlev N.
- Policy updated 2/2025.

### Removal procedure — VERIFIED
- The business notice says, for access/rectification/erasure/restriction
  and objection, email **proff@proff.dk**.
- No dedicated removal form/self-service was found. Free. No CPR
  requirement stated.
- FAQ limitation (https://www.proff.dk/info/hjaelp-kontakt/): Proff shows
  all active Danish companies from CVR and **does not remove a company
  profile while the company is active in CVR**. Profile update/removal is
  possible once company is no longer active in CVR.
- Scope: personal data published is for **role holders, owners,
  shareholders and beneficial owners of Danish companies** — names,
  roles, and (for sole traders) business address; not private phone
  numbers. Data sources: **CVR** (name, postcode, role) and **Risika**
  (role information).
- Legal basis in the notice: **GDPR Art. 6(1)(f)** (legitimate interests
  of customers and Proff). Retention: personal data kept 12 months after
  registration/update.

### Legal pathway — VERIFIED + INTERPRETATION
- GDPR + databeskyttelsesloven; Art. 17 erasure and Art. 21 objection to
  legitimate-interest processing.
- Because the data is published from CVR and rests on third-party
  legitimate interests, erasure will often be resisted for active
  companies; Art. 21 objection or correction is more realistic.
- **INTERPRETATION:** not a media database; media exemption does not
  apply. This service is only relevant to privacy-reclaim for users who
  are company officers/owners, not for general private individuals.

### Limitations
- CVR is public and legally mandated; Proff's copy is only one copy.
- Active company profiles are not removed.
- Data can reappear after a CVR update.
- Role data from Risika may lag corrections.
- Not a phone directory of private individuals.

---

## Shared-endpoint / ownership findings (answer to the brief)

1. **Krak + De Gule Sider: shared.** Both are brands of **Krak A/S**
   (CVR 18936984), part of **Eniro Group AB**. They use the same Eniro
   privacy policy, the same DPO (`dataprotectionoffice@krak.dk`), and an
   Eniro-hosted RTBF form (`Privacy@krak.dk`). One controller and one
   deletion channel cover both brands. Treat DGS as an alias of Krak in
   the tool's broker model; one request should cover both, but verify
   acceptance for the DGS brand [INTERPRETATION/PARTIAL].
2. **118.dk: separate owner (Nuuday/TDC), closed.** Shared *upstream
   data* (telecom operators) with Krak/DGS, not shared ownership or a
   shared removal endpoint. Remove from candidate list; it is dead as a
   service.
3. **Proff.dk: separate owner (Proff ApS / Enento Group).** No shared
   endpoint with Eniro. Do not merge with Krak/DGS. Proff.no merely uses
   Eniro as a phone/address data source.
4. **Paqle: independent.** `gdpr@paqle.com` only. Not Eniro.
   Media-adjacent; check media-database status before expecting Art. 17.

---

## Legal exemptions — verified facts vs. interpretation

**Verified (official sources):**
- GDPR applies in Denmark with *databeskyttelsesloven* (LOV nr. 289 of
  2024, https://www.retsinformation.dk/eli/lta/2024/289). § 6 permits
  processing where a GDPR Art. 6(1)(a)-(f) condition is met.
- § 3(4) of *databeskyttelsesloven* excludes processing covered by *lov om
  massemediers informationsdatabaser*; § 3(5)-(8) contain other
  publication/journalistic exemptions (media-database copies, unchanged
  published material, journalistic purposes). These exemptions only apply
  where the database is properly notified; Datatilsynet states the
  § 3(8) journalism exemption cannot be invoked for databases that are
  not notified under the media-database act
  (https://www.datatilsynet.dk/regler-og-vejledning/medier-kreditoplysninger-og-registre).
- Notification: editorial databases to Datatilsynet; publicly accessible
  databases to both Pressenævnet and Datatilsynet. For a notified public
  database, GDPR/DBL do not apply; the media-database act applies,
  including limited deletion/correction rights and Pressenævnet
  complaints.
- Teleloven § 31: directory data supply is mandatory; subscriber can
  demand suppression (§ 31(4)); Højesteret/EU case C-129/21 informed
  the planned opt-in change.

**Interpretation:**
- Krak, De Gule Sider, 118 and Proff are commercial contact/company
  directories and are **not** notified media databases; the Danish
  journalistic/publishing exemptions should not apply to them.
- Paqle is media-adjacent. Its processor role for media is documented;
  its own public profile database's notification status is **not
  verified**. If notified, GDPR rights would be replaced by the
  media-database regime; if not, GDPR applies. Paqle's own policy
  assumes GDPR.
- Do not rely on "data was already public" as a defence; the controller
  still needs a lawful basis, and erasure/objection rights still apply.

---

## CPR-number flag — IMPORTANT

- **No CPR number is requested by any fetched removal route.**
  - Krak RTBF PDF asks for name/address/phone/email/CVR + signature and
    a copy of ID. No CPR field.
  - Krak self-service uses MitID (no CPR entry by us).
  - De Gule Sider self-service uses MitID.
  - Paqle uses `gdpr@paqle.com` (no CPR field).
  - Proff uses `proff@proff.dk` (no CPR field).
- Krak/DGS privacy policy mentions CPR only for **erhvervskunder**
  (business customer administration, e.g. invoicing). Not applicable to
  private-person removal.
- **Policy for privacy-reclaim:** never collect, store or transmit CPR
  numbers, MitID credentials, or government ID images. The Krak manual
  form's ID-copy requirement must be surfaced as a warning, not handled
  by the tool.

---

## Remaining unresolved / unverified items

- Direct confirmation of Krak/DGS privacy pages (Cloudflare 403); content
  is from the official pages via search index.
- Exact De Gule Sider self-service deep link (only the kundeservice
  entry page was identified).
- Whether the Eniro RTBF PDF is accepted as-is for the De Gule Sider
  brand (same controller, but the PDF names only Krak A/S).
- Whether the draft Danish telecom opt-in amendment (effect stated
  1 Jan 2027) actually entered into force; consolidated text fetched
  still shows opt-out § 31(4).
- Paqle's notification status under *lov om massemediers
  informationsdatabaser* for its own public profile database, and
  whether `paqle.com` is an active alias for `paqle.dk`.
- 118.dk current live page (direct fetch timed out); closure is
  established from Nuuday's official press release and search-indexed
  homepage text.
- No official Proff.dk self-service removal page exists; email is the
  only documented route.

---

## Replacement for 118.dk

**Verification date: 2027-01-01.** All 118.dk facts in the section above
remain valid (service closed). This section records the replacement search.

### Recommended replacement: Findvirk — findvirk.dk

**Why it fits:** live Danish people/company search that publishes personal
data about individuals (names, roles, connections, and addresses where CVR
exposes them), is an independent controller, and has a dedicated, free,
published removal form. Fits the brief's "sites aggregating CVR data with a
removal route" option.

| Field | Verified detail |
|---|---|
| Service | Findvirk.dk — Danish CVR/company and person search; FAQ states "Du kan søge på et personnavn og se vedkommendes roller og tilknytninger til virksomheder." |
| Controller / CVR | CVR **41892358**, registered as **DanskAdresseAPI**, an *enkeltmandsvirksomhed* (sole proprietorship); owner **Casper Hanberg Rehné**; Schaubparken 22, 6700 Esbjerg [site footer, findvirk CVR page]. Brand "Findvirk" is not itself a separate CVR entity. |
| Ownership | Independent sole proprietorship; not Krak A/S / Eniro, not Proff ApS / Enento, not Paqle. |
| Privacy policy | https://findvirk.dk/privatliv (updated 22 Dec 2026; fetched 2027-01-01). |
| Removal procedure | https://findvirk.dk/fjern-data (fetched 2027-01-01): choose a person/company/CVR result, state reason, submit contact name + email. Response promised within **30 days**. Agent confirmed removal also applies to **DanskCVRAPI** (the data source). Covers: CVR **personsider**, personally owned businesses (e.g. sole traders, I/S), and a company address registered at the person's residence. |
| Cost | Free. |
| Identity info requested | Name, e-mail, reason for removal, and the specific result. No CPR number or ID-copy requirement stated. |
| Legal basis (as stated) | GDPR **Art. 6(1)(f)** legitimate interest for CVR data; rights under GDPR; complaints to **Datatilsynet**. No media-database exemption applies [INTERPRETATION]. |
| Limitations | CVR is the source; Findvirk can only remove its copy (and DanskCVRAPI's). The data remains in the official CVR register (corrections at Erhvervsstyrelsen/virk.dk). Removal covers only CVR-derived people/role data, not phone-directory listings or general web copies. Records may reappear after future CVR updates unless suppression is retained. We did not submit the form (constraint); the procedure is verified as published and the page is live. |
| Sources fetched | https://findvirk.dk/fjern-data, https://findvirk.dk/privatliv, https://findvirk.dk/om, https://findvirk.dk/kontakt, https://findvirk.dk/virksomhed/41892358. |

**Note on identity:** The form asks for name and e-mail, and Findvirk's
policy says requests are processed in DanskCVRAPI's system. Allow extra
verification if they ask; do not send CPR.

### Other candidates checked (why not selected)

- **RingTjek — ringtjek.dk (runner-up).** Independent controller
  **Moselstudio ApS, CVR 46617762**; live site. Documented removal form
  https://ringtjek.dk/fjern-oplysninger and privacy page
  https://ringtjek.dk/privatliv. Phone-number identity is suppressed
  immediately on a valid request. **Not selected:** the site says private
  identities are not part of its first public SEO launch and that it does
  not load CVR person/owner profiles, so it is less clearly "publishes
  personal data about individuals" today. Keep as a documented fallback.
- **Telefonbogen — telefonbogen.dk.** Outer wrapper and removal path
  https://www.telefonbogen.dk/folk/udmeldelse exist, but the inner host
  (telefonbogen.dk) timed out on 2027-01-01; controller, privacy policy and
  removal content could not be verified. **UNVERIFIED.**
- **Oplysningen — oplysningen.dk.** Connection refused on 2027-01-01; no
  working service found. **Unsuitable.**
- **Telefonnummer.dk.** Frigg Tech A/S, CVR 41949031 (verified on site).
  Live reverse-lookup/review site, but only a generic contact form and a
  boilerplate privacy policy; no documented deletion/removal route.
  **Not selected.**
- **Nummeropslag.dk.** LynBro ApS, CVR 46321499. Privacy policy explicitly
  says it does not store names of private individuals (company data and
  anonymous number reports only). **Not a people directory.**
- **TelefonbogAPI.dk.** Predicti ApS, CVR 43022032; published removal
  contact `hej@predicti.com` with required phone/name/request/documentation.
  Independent and documented, but it is a B2B phone-directory API rather
  than a consumer-facing directory. **Fallback only.**
- **cvrprofil.dk.** Removal via `info@cvrprofil.dk`; published policy points
  complaints to the Estonian data-protection authority. Publishes CVR
  personal data, but foreign-controller posture and no dedicated form make
  it weaker than Findvirk. **Not selected.**
- **Eniro's other Danish brands (incl. Krak, De Gule Sider).** Excluded:
  same controller (Krak A/S) and shared removal endpoint.
- **118.dk successor.** No successor service found from official sources;
  Nuuday/TDC closed the service and the site.

### Recommendation

Use **Findvirk (findvirk.dk)** as the fifth Danish MVP entry. It has a
verified, currently live, free removal form, a clear controller, no CPR
requirement, and explicit handling of CVR personsider. Retain the caveat
that it is a CVR-data people-search, not a telephone directory, and that
removal cannot change the official CVR register.

---

## Addendum — Task 10 re-verification (2027-01-01)

Re-fetched privacy-policy and email-source URLs with the web fetch tool before
populating `registries/dk.json`.

| URL | Date | Result |
|---|---|---|
| https://www.krak.dk/hjaelp/vilkaar/privatlivspolitik | 2027-01-01 | HTTP 403 (Cloudflare); content not readable. |
| https://www.krak.dk/kundeservice/private | 2027-01-01 | HTTP 403. |
| https://static5.eniro.com/rfi/RTBF_DK.pdf | 2027-01-01 | Not readable: fetch tool returned "unsupported content type: application/pdf"; `Privacy@krak.dk` not directly confirmed. |
| https://www.degulesider.dk/hjaelp/vilkaar/privatlivspolitik | 2027-01-01 | HTTP 200; policy readable, confirms Krak A/S controller; DPO email obfuscated, no un-obfuscated address. |
| https://www.paqle.dk/about/privacy-policy | 2027-01-01 | HTTP 200 but JS shell only; `gdpr@paqle.com` not visible. |
| https://www.paqle.dk/about/gdpr | 2027-01-01 | HTTP 200 but JS shell only; no email text. |
| https://www.proff.dk/info/integritetspolicy/ | 2027-01-01 | HTTP 200 but navigation shell only; no email text. |
| https://www.proff.dk/info/privacy-notice-business/ | 2027-01-01 | HTTP 200; `proff@proff.dk` confirmed for erasure/objection requests. |
| https://findvirk.dk/fjern-data | 2027-01-01 | HTTP 200; removal form live, 30-day response, covers DanskCVRAPI. |
| https://findvirk.dk/privatliv | 2027-01-01 | HTTP 200; policy live, controller CVR 41892358. |

Outcome encoded in the registry: Proff email `verified: true`; Krak and De
Gule Sider shared email `Privacy@krak.dk` `verified: false` (403/PDF
unreadable) with explanatory notes; Paqle `gdpr@paqle.com` `verified: false`
(JS shell) with notes. Krak/DGS keep separate self-service pathways and carry
the same shared endpoint. Findvirk form is `verified: true`.
