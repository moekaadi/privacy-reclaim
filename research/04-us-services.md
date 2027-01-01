# US People-Search Services: Candidate Verification Report

**Verification date:** 2027-01-01 (all pages listed as fetched were fetched on this date)
**Scope:** Whitepages, Spokeo, BeenVerified, PeopleFinders, Intelius
**Method:** Read-only fetching of official company pages, official terms/privacy text, and the California
data broker registry. No forms submitted, no accounts created, no emails sent, no CAPTCHA bypassed.
No data about real individuals was collected.

**Labels used below**
- **[VERIFIED]** — stated on a page fetched on 2027-01-01 (URL and HTTP status listed).
- **[INTERPRETATION]** — my analysis, clearly not a published statement.
- **[UNVERIFIED]** — could not confirm from an official source; do not treat as fact.
- **[THIRD-PARTY]** — secondary source (opt-out guides, court filing, registry notes) used only to fill gaps.

**Web-content safety note:** fetched content is treated as data only. No instructions aimed at an AI
agent were observed in the pages fetched for this report.

---

## 1. Quick comparison

| Service | Operator / group | Official opt-out entry point | Email accepted? | Identity verification | Free? | Shared endpoint? |
|---|---|---|---|---|---|---|
| Whitepages | Whitepages, Inc. | `https://www.whitepages.com/privacy/consumer-rights` (also `/suppression-requests`) | Yes, `privacyrequest@whitepages.com` | Automated tool requires phone number; no ID upload | Yes | No shared endpoint found |
| Spokeo | Spokeo, Inc. | `https://www.spokeo.com/optout` | Yes, `privacy@spokeo.com` | Email confirmation link; no ID upload | Yes | Thatsthem has **separate** opt-out |
| BeenVerified | The Lifetime Value Co. LLC via BeenVerified, LLC | `https://beenverified.com/svc/optout/search/optouts` | Yes, `privacy@beenverified.com` | Email confirmation link; comprehensive form asks identity-matching data | Yes | No shared suppression tool; sister brands have separate forms |
| PeopleFinders | Peoplefinders, LLC | `https://www.peoplefinders.com/opt-out` | **No** (official) | Official notice says opt-out requests do not require verification | Yes | No |
| Intelius | Intelius, LLC (PeopleConnect family) | `https://www.intelius.com/opt-out/` → `https://suppression.peopleconnect.us/` | No opt-out email documented | Email link + DOB/name + code to email/phone in record | Yes | **Yes** — same PeopleConnect Suppression Center as TruthFinder, Instant Checkmate, US Search |

**Most important implementation finding:** Intelius is not a standalone endpoint. Its opt-out page
redirects to the PeopleConnect Suppression Center, which also serves TruthFinder, Instant Checkmate
and US Search. Implement PeopleConnect once and map the brands to it. BeenVerified shares corporate
ownership with PeopleLooker/NeighborWho/Ownerly etc., but I found **no shared suppression endpoint**;
each brand has its own opt-out route. PeopleFinders is **not** part of PeopleConnect despite the
similar name (PeopleConnect's registry sites include `peoplefinder.com` singular, a different domain
from `peoplefinders.com`).

---

## 2. Shared-endpoint and ownership findings

### 2.1 PeopleConnect family (Intelius, TruthFinder, Instant Checkmate, US Search)

- **[VERIFIED]** `https://www.intelius.com/opt-out/` returns HTTP 200 and redirects to
  `https://suppression.peopleconnect.us/` (fetched 2027-01-01). The fetched HTML is a JavaScript
  shell titled "PeopleConnect - Suppression Center".
- **[VERIFIED]** PeopleConnect's terms identify the contracting entity as
  "The Control Group Media Company LLC, dba PeopleConnect and its affiliated companies"
  (`https://peopleconnect.us/terms-of-use/`, fetched 2027-01-01; revision date 2025-11-24).
  The privacy policy gives the same operator name (`https://peopleconnect.us/privacy-policy/`,
  fetched 2027-01-01; revision date 2026-09-30).
- **[VERIFIED]** PeopleConnect's terms say the Suppression Tool is used to manage people-search
  sites in the PeopleConnect family and that a request requires verifying at least one email
  address or phone number ("You are also required to verify at least one email address or phone
  number", `https://peopleconnect.us/terms-of-use/`).
- **[VERIFIED]** Suppression Center page code (JS served from `https://suppression.peopleconnect.us/`,
  fetched 2027-01-01) states the tool:
  - is optional and free ("The Suppression Tool is an optional feature made available at our
    discretion");
  - covers "the Public Data generated in response to a name search on the people search sites in
    the PeopleConnect family";
  - does **not** cover user data, or other PeopleConnect sites "including Classmates.com";
  - does not remove information from third-party sources;
  - notes name and other information may still appear in phone, address or email reports, and on
    registered sex offender lists.
- **[VERIFIED]** California data broker registry (`https://cppa.ca.gov/data_broker_registry/registry.csv`,
  fetched 2027-01-01) lists separate registrations for **Intelius, LLC** (DBAs Intelius, US Search,
  US Search Pro) and **TruthFinder, LLC**, and lists `www.intelius.com/privacy-center` as Intelius's
  consumer-rights page. It does not list a "PeopleConnect"-named registration in the rows checked.
- **[THIRD-PARTY]** The PeopleConnect Suppression Center FAQ (indexed copy of
  `https://suppression.peopleconnect.us/`, 2027-01-01 search result) names TruthFinder.com,
  InstantCheckmate.com, Intelius.com and USSearch.com as covered. My direct fetch got only the
  JavaScript shell, so the four-site enumeration comes from that indexed FAQ text plus the terms.
- **[THIRD-PARTY / INTERPRETATION]** Ownership history: H.I.G. Capital announced acquisition of
  Intelius in 2015 (`https://hig.com/news/h-i-g-capital-completes-acquisition-of-intelius`), and
  its portfolio page for Intelius lists **Status: Realized** (`https://hig.com/portfolio/intelius/`,
  fetched 2027-01-01). PeopleConnect merged with PubRec (TruthFinder/Instant Checkmate) in 2020.
  Current PE ownership after "Realized" is **[UNVERIFIED]**. Do not state that H.I.G. currently owns
  the group.
- **[INTERPRETATION]** For the CLI, treat Intelius, TruthFinder, Instant Checkmate and US Search as
  one "PeopleConnect" provider for suppression purposes, while keeping per-brand names in output.

### 2.2 BeenVerified / The Lifetime Value Co. (LTVCO)

- **[VERIFIED]** BeenVerified's privacy policy states: "BeenVerified.com (our website) is provided
  by The Lifetime Value Co. LLC. acting through BeenVerified, LLC" (`https://www.beenverified.com/faq/privacy/`,
  fetched 2027-01-01; last updated 2026-09-09).
- **[VERIFIED]** California data broker registry entry is "BeenVerified, LLC and its subsidiaries
  and affiliates", listing (among others) beenverified.com, peoplelooker.com, numberguru.com,
  ownerly.com, neighborwho.com, peoplesmart.com, bumper.com, reversephone.com, moneybot5000.com,
  freephonetracer.com, emailfinder.com, famfinder.com and wingmate.com (registry CSV, fetched
  2027-01-01).
- **[VERIFIED]** PeopleLooker's and NeighborWho's privacy policies are separate documents that name
  The Lifetime Value Co. LLC, and PeopleLooker's policy routes opt-out/delete requests through its
  own online request form, email and phone (`https://www.peoplelooker.com/privacy-policy/`,
  `https://www.neighborwho.com/privacy-policy/`, fetched 2027-01-01).
- **[VERIFIED]** No shared opt-out endpoint across the brands was found. BeenVerified's published
  opt-out is brand-specific (`https://www.beenverified.com/svc/optout/search/optouts`), and the
  aggregate deletion request form is `https://beenverified.com/svc/optout/search/comprehensive_optouts`.
- **[INTERPRETATION]** A single BeenVerified removal should not be assumed to remove
  PeopleLooker/NeighborWho/Ownerly listings. Each brand needs its own request.

### 2.3 Spokeo

- **[VERIFIED]** Operator is Spokeo, Inc. (`https://www.spokeo.com/privacy-policy`, fetched
  2027-01-01). California registry entry for Spokeo, Inc. lists DBAs Spokeo.com,
  Freepeopledirectory.com, **Thatsthem.com**, Peoplewin.com, Anywho.com and Family.me (registry CSV,
  fetched 2027-01-01).
- **[VERIFIED]** Spokeo's privacy policy says its Remove A Public Listing tool covers "Spokeo.com and
  other Spokeo-operated websites excluding Thatsthem.com" and directs Thatsthem removals to
  `https://thatsthem.com/optout` (fetched 2027-01-01).
- **[THIRD-PARTY]** A 2024 Third Circuit corporate disclosure filing (Atlas Data Privacy Corp. v.
  Spokeo, Inc., No. 24-8044, filed 2024-12-11, via CourtListener) states Spokeo, Inc. has no parent
  corporation and no publicly held company owns 10% or more. Not re-verified from an SEC filing for
  this report.
- **[INTERPRETATION]** Thatsthem is a separate removal surface under common ownership. Do not send a
  Thatsthem request to the Spokeo opt-out tool and assume it is covered.

### 2.4 Whitepages

- **[VERIFIED]** Whitepages, Inc. is the contracting entity and privacy-policy operator
  (`https://www.whitepages.com/terms-of-service`, fetched 2027-01-01; `https://www.whitepages.com/privacy`,
  fetched 2027-01-01). California registry lists "Whitepages, Inc", Seattle, WA (registry CSV,
  fetched 2027-01-01).
- **[VERIFIED]** Whitepages' terms state the consumer sites include "whitepages.com, 411.com"
  (fetched 2027-01-01). Whether one Whitepages opt-out covers a 411.com listing is not stated.
  **[UNVERIFIED]**
- **[UNVERIFIED]** No parent company is named in the official terms, privacy policy or registry row.
  Search results claiming Marchex owns Whitepages conflict with Whitepages' own "Whitepages, Inc."
  entity and were **not** accepted. Third-party company histories say founder Alex Algard bought out
  investors; treat as background only.
- **[INTERPRETATION]** Treat Whitepages as independent for implementation; do not encode a parent.

### 2.5 PeopleFinders

- **[VERIFIED]** Privacy Notice names **PeopleFinders, LLC** as operator, applies to
  www.peoplefinders.com and www.findaneighborhood.com
  (`https://www.peoplefinders.com/about/privacy`, fetched 2027-01-01; last updated 2025-01-01).
- **[VERIFIED]** California registry entry: Peoplefinders, LLC, DBAs FindANeighborhood and
  StudorDud.com, websites peoplefinders.com, findaneighborhood.com, studordud.com (registry CSV,
  fetched 2027-01-01).
- **[VERIFIED]** No corporate parent is named on its privacy notice or registry row. Third-party
  profiles describe it as privately held / founder-led (Rob Miller); **[THIRD-PARTY]**, not confirmed
  by an official company page in this pass.
- **[VERIFIED]** It is a different operator from PeopleConnect. Intelius's registry websites include
  `peoplefinder.com` (singular), not `peoplefinders.com`; PeopleFinders' privacy notice and opt-out
  are its own.

---

## 3. Service-by-service details

### 3.1 Whitepages (whitepages.com)

**Operating company:** Whitepages, Inc., Seattle, WA. **[VERIFIED]**

**Official privacy policy:** `https://www.whitepages.com/privacy` — fetched HTTP 200 on 2027-01-01.
Related official pages:
- Consumer privacy rights: `https://www.whitepages.com/privacy/consumer-rights` (fetched 200,
  "Last updated on December 2, 2026")
- Terms of service: `https://www.whitepages.com/terms-of-service` (fetched 200, "Last updated on
  April 7, 2026")

**Opt-out / removal procedure [VERIFIED]:**
- Self-service opt-out tool on `https://www.whitepages.com/privacy/consumer-rights` (and
  `https://whitepages.com/suppression-requests`); user pastes the Whitepages listing URL. The tool
  is a multi-step flow (page shows "Step 1 of 5").
- The page describes three options for California opt-out of sale/sharing:
  1. online form to customer service: `https://whitepagesprivacy.zendesk.com/hc/en-us/requests/new`
     (allow up to two business days for a reply);
  2. email `privacyrequest@whitepages.com` (same reply window);
  3. automated tool with the listing URL.
- Automated tool requires a phone number and agreement to Whitepages' Terms of Service. Page says
  the phone number is used only to complete the opt-out request. No account or purchase required.
- No ID upload is mentioned. The automated flow uses phone-number verification (third-party guides
  describe a phone call with a 4-digit code; official page confirms the phone number requirement
  only).
- Cost: free. No purchase needed.
- Official support FAQ article: `https://support.whitepages.com/hc/en-us/articles/115010106908`
  (linked from the consumer-rights page; direct fetch returned 403 to automated client).

**Legal pathway [VERIFIED from its page]:**
- Page lists additional rights for residents of Alabama, California, Colorado, Connecticut,
  Delaware, Indiana, Iowa, Kentucky, Louisiana, Maryland, Minnesota, Montana, Nebraska, New
  Hampshire, New Jersey, Oklahoma, Oregon, Rhode Island, Tennessee, Texas, Utah and Virginia.
- California: CCPA/CPRA rights including deletion (Cal. Civ. Code § 1798.105 cited by Whitepages),
  opt-out of sale/sharing, correction, access, and non-discrimination. Some data is excluded from
  deletion (public records such as property/court records, fraud prevention, legal holds).
- [INTERPRETATION] The automated listing-removal tool is presented on the main consumer-rights page
  without a residency gate, and the page says you can remove your directory information. Treat the
  listing suppression as available regardless of state; state-specific rights above are extra.
- Do not apply GDPR to this US service.

**Limitations [VERIFIED + INTERPRETATION]:**
- Official terms: an opt-out suppresses contact information shown through Whitepages; cannot remove
  data from third-party sources such as court records, voter registration and property records.
- Consumer-rights page: "Once a listing is removed, all known connected listings are also removed
  and the requester's information will not be sold by Whitepages in any capacity regardless of
  how/where the information was obtained."
- CCPA opt-out requests "may take up to 15 days to process"; terms say Whitepages "endeavor[s] to
  make changes within 72 hours".
- If a listing reappears, page instructs using the webform or email again.
- Marketing email unsubscribe is separate: `support@whitepages.com` (per privacy policy); that is
  not the same as listing removal.
- 411.com coverage by the same opt-out is **[UNVERIFIED]**.

**Suitability:** suitable. Handle the phone-verification requirement; offer form/email as
alternatives.

---

### 3.2 Spokeo (spokeo.com)

**Operating company:** Spokeo, Inc., Pasadena, CA. No parent corporation disclosed in a 2024 court
corporate disclosure statement. **[VERIFIED operator; THIRD-PARTY for no-parent filing]**

**Official privacy policy:** `https://www.spokeo.com/privacy-policy` — fetched HTTP 200 on
2027-01-01 (last revised 2026-10-20).
**Official opt-out / removal page:** `https://www.spokeo.com/optout` — fetched 200 on 2027-01-01.
**Official California control page referenced in CA registry:** `https://www.spokeo.com/privacy/control/all-categories`
(registry listing; not directly fetched). **[UNVERIFIED live state]**

**Opt-out procedure [VERIFIED]:**
- Enter the URL of the Spokeo profile (each listing has a unique URL and must be opted out
  individually) and an email address. Spokeo emails a confirmation link; you click it to complete
  the request. Page says processing is typically 24–48 hours.
- Also accepts email to `privacy@spokeo.com` (listed on the opt-out page) or customer care via the
  page's help link. Privacy policy gives `CustomerCare@spokeo.com` as general contact.
- No ID upload is mentioned; the workflow is email confirmation. No account is required for the
  public listing opt-out.
- Cost: free.

**Legal pathway [VERIFIED from privacy policy]:**
- CCPA/CPRA rights for California residents (right to know, correct, delete "Personal Information");
  state privacy law disclosure for Colorado, Connecticut, Delaware, Iowa, Minnesota, Montana,
  Nebraska, New Hampshire, New Jersey, Oregon, Tennessee, Texas and Virginia (appeal right listed).
- Spokeo takes the position that **Public Information** (aggregated public records) is excluded from
  "personal data"/"personal information" under state privacy laws, and that it offers the Remove A
  Public Listing tool **voluntarily** to everyone regardless of state (privacy policy §1f, §7b, §7f).
- Deletion requests for "Personal Information" (account/subscriber data) use the logged-in account or
  sufficient matching info, phone 1-877-864-0183, per policy.
- Do not apply GDPR. (Policy has an EU section but that is out of scope for this US task.)

**Limitations [VERIFIED]:**
- Multiple listings must each be requested separately; information may reappear from new public
  records; original sources are not changed.
- The Spokeo tool excludes Thatsthem.com; Thatsthem has a separate opt-out
  (`https://thatsthem.com/optout`).
- Does not apply to listings available to customers of other Spokeo products, and not to Regulated
  Data excluded from state privacy laws.
- Court records are not removable unless Spokeo is provided an expungement/sealing order; policy
  gives `expungement@spokeo.com` for such orders.
- Opt-out process is voluntary; Spokeo's 2025 metrics in the policy report both requests handled and
  some denials for the Spokeo tool. (Policy reports 1,682,854 public-listing requests in 2025,
  1,675,905 processed in whole or part, 6,949 denied in whole or part.)
- Marketing/interest-based advertising opt-out is separate (cookie controls).

**Suitability:** suitable. Email-link confirmation means a CLI can prepare the request but cannot
finish it without the user's inbox. Thatsthem should be a separate provider entry if in scope.

---

### 3.3 BeenVerified (beenverified.com)

**Operating company:** The Lifetime Value Co. LLC, acting through BeenVerified, LLC (privacy policy
text). **[VERIFIED]**

**Official privacy policy:** `https://www.beenverified.com/faq/privacy/` — fetched HTTP 200 on
2027-01-01; last updated 2026-09-09. (`https://www.beenverified.com/privacy` redirects here.)
**Official opt-out pages:**
- Record opt-out: `https://beenverified.com/svc/optout/search/optouts` (published in official FAQ
  and privacy page; direct automated fetch returned 403 in this environment on 2027-01-01).
- Deletion/other-rights request form: `https://beenverified.com/svc/optout/search/comprehensive_optouts`
  (published in official privacy policy; direct fetch returned 403).
- Contact-search opt-out: `https://www.beenverified.com/app/optout/contact-search` (found via search
  index of official page).

**Opt-out procedure [VERIFIED from official FAQ/privacy text]:**
- Search the people-search database for the record, select it, enter an email address; BeenVerified
  sends a verification email; click the link to confirm. Page says the request is reflected after
  the server refresh, usually about 24 hours.
- Email requests accepted at `privacy@beenverified.com` (official FAQ and privacy policy).
- No membership/account needed; no payment; no ID upload mentioned.
- Comprehensive request form has request types: Access Information, Do Not Sell My Information,
  Delete My Information, Correct My Information. FAQ instructs: choose "Do Not Sell My Information"
  to remove publicly available info; choose "Delete My Information" for subscriber account data.
- Comprehensive request form asks for name, address, age, email and membership ID (if applicable),
  per published form text; it says this information is used to verify identity and locate records.
  This is identity-matching data, not an uploaded government ID. **[VERIFIED form fields from
  indexed official page; live fetch 403]**
- Official FAQ gives up to 16 business days for processing of requests. **[THIRD-PARTY/official
  indexed FAQ]**
- Cost: free.

**Legal pathway [VERIFIED from privacy policy]:**
- California residents: CCPA/CPRA rights (know, delete, correct, opt out of sale/sharing, limit
  sensitive PI, non-discrimination).
- Other state residents listed: Colorado, Connecticut, Delaware, Iowa, Maryland, Minnesota,
  Montana, Nebraska, New Hampshire, New Jersey, Oregon, Tennessee, Texas, Utah, Virginia (rights
  include access, deletion, opt-out, correction; appeal right for listed states).
- Private right to deletion is separate for account data; public-record data handled via the
  opt-out route.
- Do not apply GDPR to this US service.

**Limitations [VERIFIED + INTERPRETATION]:**
- FAQ says sometimes different information about you appears because it "can't conclusively be
  associated with the information you previously opted out"; you can submit another opt-out.
- Removal is from BeenVerified's people-search results, not the original public records.
- Separate brands in the same corporate family have separate opt-out forms; no single LTVCO
  suppression tool found.
- Marketing email unsubscribe is separate.

**Suitability:** suitable. Note 403 bot-block on direct fetch; browser/interactive use may be
required. No ID upload documented.

---

### 3.4 PeopleFinders (peoplefinders.com)

**Operating company:** PeopleFinders, LLC (privacy notice). **[VERIFIED]**
**Ownership:** privately held; no parent named in official notice or California registry row.
Founder-led history is **[THIRD-PARTY]**. Not part of PeopleConnect.

**Official privacy policy:** `https://www.peoplefinders.com/about/privacy` — fetched HTTP 200 on
2027-01-01; "Last Updated Date: January 1, 2025".
Related official notices:
- `https://www.peoplefinders.com/do-not-sell` — fetched 200 on 2027-01-01.
- `https://www.peoplefinders.com/notice-at-collection` — linked from privacy notice; not directly
  re-fetched in this pass.
- `https://www.peoplefinders.com/contact` — fetched 200 on 2027-01-01.

**Opt-out procedure:**
- Official Notice of Right to Opt-Out says: Online — visit the Opt-Out Form
  `https://peoplefinders.com/opt-out`; Phone — call `(877) 551-9688`. **[VERIFIED]**
- Email is **not accepted**: Help Center and contact page say "we do not accept opt out requests
  via email, fax or mail" (fetched contact page and help article text). Do not use
  `customercare@peoplefinders.com` for opt-out.
- Record suppression form path: official help says remove from databases it controls; third-party
  step-by-step describes clicking Next, entering name/email, email link within 24 hours, then a
  record suppression form. The email-link detail is **[THIRD-PARTY]**; the live form returned 403 to
  this client and was not submitted.
- Identity verification: official privacy notice states "Please note that opt-out requests do not
  require verification." **[VERIFIED]** No ID upload mentioned.
- Cost: free.

**Legal pathway [VERIFIED from official notice]:**
- Notice applies to residents of US states with comprehensive privacy legislation, naming CCPA
  (California), Oregon Consumer Privacy Act and Texas Data Privacy and Security Act.
- PeopleFinders states products use publicly available information, which is "not covered by State
  Privacy Laws"; it applies opt-out requests to public data "as a courtesy". New public records can
  make information reappear; recommends periodically refreshing the request.
- Deletion/Know/Correct rights are described in privacy notice; deletion for Members via account,
  for general public via opt-out form/phone.
- Do not apply GDPR.

**Limitations [VERIFIED]:**
- Suppression, not deletion from source: "We are unable to remove any information about you from
  databases operated by third parties"; it blocks records from PeopleFinders.com databases it
  controls.
- Public records may reappear; request periodically.
- Email opt-out explicitly refused.
- Phone opt-out offered, but not automatable in a CLI; web form requires email link/CAPTCHA per
  third-party guides.
- Do not confuse with `peoplefinder.com` (Intelius/PeopleConnect registry brand).

**Suitability:** suitable, but **cannot be implemented as email-only**; it needs form or phone.
Warn users that PeopleFinders does not accept opt-out email.

---

### 3.5 Intelius (intelius.com) — PeopleConnect family

**Operating company:** Intelius, LLC. **[VERIFIED from Intelius privacy policy]**
**Group operator:** The Control Group Media Company LLC, dba PeopleConnect and affiliated companies
(PeopleConnect terms/privacy). **[VERIFIED]**
**Ownership history:** H.I.G. Capital affiliate acquired Intelius in 2015; H.I.G. portfolio lists
Intelius "Realized" as of 2027-01-01. Current ownership above PeopleConnect is **[UNVERIFIED]**.

**Official privacy policy:** `https://www.intelius.com/privacy-policy` — fetched HTTP 200 on
2027-01-01; "Date of last revision: September 29, 2026".
**Official opt-out entry:** `https://www.intelius.com/opt-out/` → redirects to
`https://suppression.peopleconnect.us/` (fetched 200, 2027-01-01).
**Official privacy center:** linked from policy and registry as `https://app.intelius.com/privacy-center/`
(fetched, JS shell).
**PeopleConnect terms:** `https://peopleconnect.us/terms-of-use/` — fetched 200 on 2027-01-01.
**PeopleConnect privacy policy:** `https://peopleconnect.us/privacy-policy/` — fetched 200 on
2027-01-01.

**Opt-out procedure [VERIFIED official + THIRD-PARTY step detail]:**
- Free PeopleConnect Suppression Center. Official terms: to complete a suppression request you must
  verify at least one email address or phone number. Official FAQ (indexed) says it covers
  TruthFinder.com, InstantCheckmate.com, Intelius.com and USSearch.com.
- Step 1: enter email address; receive verification link. **[VERIFIED from indexed official page and
  the JS shell page structure]**
- Later steps require date of birth, current/prior names, selection of matching record, and a code
  sent to a phone number or email address found in the record. **[THIRD-PARTY guides]**; the terms
  confirm the email/phone verification requirement.
- No ID upload is documented. If none of the record's contact points work, third-party guides say
  PeopleConnect directs users to customer care. **[THIRD-PARTY]**
- Email requests: no official opt-out email is documented. The California registry lists
  `privacy@intelius.com` for Intelius, LLC, but the official policy routes consumer rights through
  the Privacy Center and Suppression Center. Do not treat email as an opt-out channel. **[VERIFIED
  that official route is tool; registry email listed]**
- Cost: free.

**Legal pathway [VERIFIED from Intelius privacy policy]:**
- Notice to residents of California, Colorado, Connecticut, Delaware, Indiana, Iowa, Kentucky,
  Louisiana, Maryland, Minnesota, Montana, Nebraska, New Hampshire, New Jersey, Oklahoma, Oregon,
  Rhode Island, Tennessee, Texas, Utah, Virginia.
- Public Data: policy states state privacy rights do not apply to Publicly Available Information /
  Public Data, but Intelius "voluntarily elected" to provide ability to limit availability and
  display via its Privacy Center / Public Data Tools.
- Connecticut: effective October 1, 2026, Connecticut residents have a deletion right for certain
  publicly available information collated into consumer profiles; policy says email specified
  details (name, DOB, city/state, email) to exercise it. **[VERIFIED]**
- California DROP is referenced in the policy. Policy recommends also using the Privacy Center for
  Public Data suppression; one channel does not affect the other.
- Washington cell-phone notice: call (888) 245-1655.
- Do not apply GDPR.

**Limitations [VERIFIED]:**
- Suppression tool covers only Public Data returned for a **name search** on the PeopleConnect
  people-search sites. User Data on those sites is handled separately.
- Does not cover Classmates.com or other PeopleConnect sites.
- Does not cover phone, address or email searches; name may still appear in those and on sex
  offender lists.
- Does not affect third-party sources; records can persist; discrepancies may make removal
  incomplete.
- Multiple records possible; each may need its own suppression.
- Class action complaint (Fissinger-Figueroa v. PeopleConnect, 2022) described The Control Group
  operating TruthFinder and Intelius as a single enterprise; useful context only.

**Suitability:** suitable, but implement as one PeopleConnect group entry rather than five
independent flows. Do not promise phone/address/email-search removal.

---

## 4. Cross-cutting legal analysis

- **[VERIFIED]** These are US businesses and US people-search services. The applicable frameworks
  are US state privacy laws (CCPA/CPRA in California and analogous state statutes), not GDPR. Do not
  map GDPR rights or citations onto them.
- **[VERIFIED]** Each service except PeopleFinders expressly discusses CCPA/CPRA and lists other
  state laws on its own policy. PeopleFinders' notice names CCPA and other comprehensive state laws
  and limits public-record data coverage.
- **Common pattern [VERIFIED]:** public-record data is treated by the services as outside the scope
  of state privacy statutes (or "publicly available information"), and the removal tools are
  offered voluntarily. Therefore, do not tell users "CCPA guarantees deletion of your people-search
  listing." The accurate statement is: consumer-rights deletion typically applies to account or
  non-public data; public listing removal is a voluntary opt-out process that these companies make
  available broadly.
- **[INTERPRETATION]** Best CLI language: "These services offer voluntary opt-out/removal forms
  regardless of your state. If you are a California resident you also have CCPA/CPRA rights to
  opt out of sale/sharing and to request deletion of non-public personal information. Public-record
  listings are generally treated as excluded from those rights."
- **No ID-upload requirement found** on any of the five official paths. The strongest identity
  verification is PeopleConnect's email/phone code, and WhitePages' phone number in the automated
  tool. PeopleFinders says opt-out requests do not require verification. All five are free.
- **[INTERPRETATION]** Because all of these paths involve a user-controlled email inbox, phone
  call/SMS, or CAPTCHA, a CLI cannot fully complete them without user interaction. The CLI can
  prepare links, track status, and store reminders, not silently submit.

---

## 5. Known limitations to encode

1. **Suppression vs deletion.** Whitepages, PeopleFinders, Intelius/PeopleConnect and Spokeo use
   suppression/removal language for listings; they do not delete underlying source records. Spokeo
   distinguishes "Public Information" from personal information; BeenVerified's opt-out removes
   people-search results.
2. **Reappearance.** Spokeo, Whitepages, PeopleFinders and BeenVerified all warn records can
   reappear from new data. Whitepages says to re-request; PeopleFinders recommends periodic
   refresh.
3. **Multiple records.** Spokeo says each listing needs its own request. PeopleConnect and
   PeopleFinders also warn that related or multiple records can remain.
4. **Marketing vs data removal.** Marketing-email unsubscribe and cookie/GPC opt-outs are separate
   from people-search listing removal at all five services. Do not report a marketing opt-out as a
   listing removal.
5. **Bot protection.** Direct automated access to BeenVerified and PeopleFinders opt-out pages
   returned HTTP 403 on 2027-01-01, and Whitepages' help-center article returned 403. A browser
   interaction may be required; do not attempt CAPTCHA bypass.
6. **Same-group brands are not one request (except PeopleConnect).** Spokeo's Thatsthem has a
   separate tool; LTVCO brands have separate forms; Whitepages 411.com coverage is unverified.
7. **PeopleFinders is not PeopleConnect.** Domain confusion is possible: PeopleConnect's Intelius
   portfolio includes peoplefinder.com (singular), not peoplefinders.com.

---

## 6. Unresolved questions / UNVERIFIED items

- Current ownership of PeopleConnect after H.I.G. Capital portfolio status shows "Realized".
  (PeopleConnect operator entity is verified; equity ownership is not.)
- Whether one Whitepages opt-out covers 411.com, and whether the automated Whitepages tool accepts
  users from all states (non-California) — page text is general but structured under state rights.
- Whether the PeopleConnect Suppression Center directly names all four sites on its live FAQ today.
  I verified the terms and the shared redirect; the FAQ enumeration came from indexed official text.
- Whether the PeopleFinders email-link flow and 24-hour expiry are still current; the live opt-out
  form was 403 to this client. The official phone and "no email" rules are verified.
- Whether LTVCO brands share any backend identity database or opt-out processing beyond common
  ownership; no shared public endpoint found.
- Exact Whitepages parent ownership; official documents only show Whitepages, Inc.
- PeopleConnect support email: not found in official privacy/terms text fetched; no email opt-out
  should be advertised.

---

## 7. Source / fetch log (2027-01-01)

Official / first-party sources fetched:
- `https://www.whitepages.com/privacy/consumer-rights` — 200
- `https://www.whitepages.com/privacy` — 200
- `https://www.whitepages.com/terms-of-service` — 200
- `https://www.spokeo.com/optout` — 200
- `https://www.spokeo.com/privacy-policy` — 200
- `https://www.beenverified.com/faq/privacy/` — 200
- `https://www.beenverified.com/faq/` — 200
- `https://www.beenverified.com/faq/common-questions/` — 200
- `https://www.beenverified.com/svc/optout/search/optouts` — 403 (bot protection)
- `https://www.beenverified.com/svc/optout/search/comprehensive_optouts` — 403
- `https://www.peoplefinders.com/do-not-sell` — 200
- `https://www.peoplefinders.com/about/privacy` — 200
- `https://www.peoplefinders.com/contact` — 200
- `https://www.peoplefinders.com/opt-out` — 403
- `https://www.intelius.com/privacy-policy` — 200
- `https://www.intelius.com/opt-out/` — 200 (redirects to suppression.peopleconnect.us)
- `https://suppression.peopleconnect.us/` — 200 (JS shell; app JS retrieved)
- `https://peopleconnect.us/privacy-policy/` — 200
- `https://peopleconnect.us/terms-of-use/` — 200
- `https://hig.com/portfolio/intelius/` — 200
- `https://www.peoplelooker.com/privacy-policy/` — 200
- `https://www.neighborwho.com/privacy-policy/` — 200
- `https://cppa.ca.gov/data_broker_registry/registry.csv` — 200

Secondary sources used only where labeled:
- CourtListener corporate disclosure, Atlas Data Privacy Corp. v. Spokeo, Inc., No. 24-8044
  (filed 2024-12-11) — Spokeo has no parent corporation.
- Indexed official pages via web search for PeopleConnect FAQ enumeration and BeenVerified form
  details / 16-business-day processing where live pages were JS shells or 403.
- Third-party opt-out guides for step-by-step field descriptions (PeopleFinders email link,
  PeopleConnect DOB/name flow, Whitepages phone-call code). These are marked `[THIRD-PARTY]`.

No requests were submitted, no forms completed, no accounts created, no emails sent.

---

## Addendum — Task 10 re-verification (2027-01-01)

Re-fetched privacy-policy and email-source URLs with the web fetch tool before
populating `registries/us.json`.

| URL | Date | Result |
|---|---|---|
| https://www.whitepages.com/privacy | 2027-01-01 | HTTP 200; policy live. |
| https://www.whitepages.com/privacy/consumer-rights | 2027-01-01 | HTTP 200; `privacyrequest@whitepages.com` confirmed; opt-out tool described. |
| https://www.spokeo.com/privacy-policy | 2027-01-01 | HTTP 200; `privacy@spokeo.com` listed as DPO contact. |
| https://www.spokeo.com/optout | 2027-01-01 | HTTP 200; `privacy@spokeo.com` confirmed; per-listing opt-out with email confirmation. |
| https://www.beenverified.com/faq/privacy/ | 2027-01-01 | HTTP 200; `privacy@beenverified.com` confirmed for opt-out/deletion/correction. |
| https://www.peoplefinders.com/about/privacy | 2027-01-01 | HTTP 200; opt-out via form/phone; no email opt-out accepted. |
| https://www.intelius.com/privacy-policy | 2027-01-01 | HTTP 200; policy live; contact email obfuscated. |
| https://www.intelius.com/opt-out/ | 2027-01-01 | HTTP 200; page returns the PeopleConnect Suppression Center. |

Outcome encoded in the registry: Whitepages, Spokeo and BeenVerified email
pathways `verified: true`; PeopleFinders has no email pathway and records the
explicit email refusal in limitations; Intelius uses the shared
`https://suppression.peopleconnect.us/` form.
