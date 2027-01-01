# Supported services (MVP)

The registry contains **25 verified services**: 15 in Sweden (SE), 5 in
Denmark (DK) and 5 in the United States (US). The 10 additional Swedish
services are listed in `research/06-sweden-additional-brokers.md`. The EU registry is reserved and
empty (the preview path prints "EU registry is planned but empty in MVP.";
`--list` prints "EU: planned, no verified services yet").

**All entries were last verified: 2027-01-01.** Each registry entry carries
source URLs and verification dates (`registries/se.json`, `dk.json`,
`us.json`, `eu.json`). `python privacy_reclaim.py --list` shows the current
methods, verification date and status (including `UNVERIFIED` email endpoints).

## How pathways work

Each active service gets **one primary pathway**: a verified email if one
exists, otherwise the first manual pathway in registry order. Alternative
routes are shown in the preview as optional alternatives you may take
yourself. Unverified email endpoints are **never used for sending** — they are
manual-only guidance until re-verified. Removal of data from a broker does not
propagate to source registers (SPAR, CVR, public records) or other
directories.

## Sweden

| ID | Service | Operator | Primary pathway | Other routes | Email sending | Key limitations |
|---|---|---|---|---|---|---|
| `se-hitta` | Hitta | Hittapunktse AB (Fonecta Group Oy) | Guided manual: BankID self-service <https://hitta.se/kontakta-oss/ta-bort-kontaktsida> | Postal request with ID copy | None (no email published) | Utgivningsbevis (2004-06-23–2034-06-22); Hitta states GDPR does not apply to its published directory data; removal only from hitta.se, no propagation; BankID or written request required |
| `se-eniro` | Eniro | Eniro Sverige AB (Eniro Group AB) | Guided manual: BankID self-service <https://uppdatera.eniro.se/person> | Private customer-service form <https://eniro.se/kundservice/privat> | None (DPO email obfuscated) | Utgivningsbevis (2009-11-04–2029-12-10); GDPR applicability contested; does not remove Skatteverket/telecom sources; sources address data from Valitive AB |
| `se-ratsit` | Ratsit | Ratsit AB | **Email** `gdpr@ratsit.se` (verified) | BankID self-service <https://www.ratsit.se/tabort> (up to 24 h); contact form <https://www.ratsit.se/kontakt> | Verified | Utgivningsbevis (2007-03-08–2027-04-27 — re-check register after expiry); removal is from public search only; data may reappear; may result in blocking rather than true deletion |
| `se-mrkoll` | Mrkoll | Nusvar AB | Guided manual: BankID full removal <https://mrkoll.se/om/ta-bort> (up to 24 h) | Partial hiding of phone/address <https://mrkoll.se/om/andra-uppgifter>; customer-service form <https://mrkoll.se/om/kundservice/> | None (email obfuscated) | Utgivningsbevis (2018-10-05–2028-10-04); IMY decision IMY-2025-11707 of 2026-11-03 (Art. 17) issued a reprimand — **appealable, not final; appeal status unconfirmed (2027-01-01)**; partial route is not full removal; company/court records separate |
| `se-merinfo` | Merinfo | Merinfo Sverige AB | **Email** `info@merinfo.se` (verified) | Removal page <https://www.merinfo.se/ta-bort-mina-uppgifter> (JS-rendered; BankID) | Verified | Utgivningsbevis (2013-03-04–2033-03-23); company info cannot be removed; data mirrors source registers and may be re-fetched; no published handling time |

## Denmark

| ID | Service | Operator | Primary pathway | Other routes | Email sending | Key limitations |
|---|---|---|---|---|---|---|
| `dk-krak` | Krak | Krak A/S (CVR 18936984), Eniro Group AB | Guided manual: MitID self-service <https://opdater.krak.dk/person> | Signed RTBF PDF with ID copy (post/email) <https://static5.eniro.com/rfi/RTBF_DK.pdf>; shared `Privacy@krak.dk` shown as unverified manual-only | None (`Privacy@krak.dk` **unverified**, manual-only) | Source data from telecom operators; changes can take weeks and may be overwritten; advertiser data out of scope for RTBF; MitID + registered phone required; shares controller and email endpoint with De Gule Sider; policy page returned HTTP 403 during verification |
| `dk-degulesider` | De Gule Sider | Krak A/S (same controller as Krak) | Guided manual: MitID self-service via <https://www.degulesider.dk/kundeservice/private> | Shared Eniro/Krak RTBF PDF; shared `Privacy@krak.dk` unverified manual-only | None (`Privacy@krak.dk` **unverified**, manual-only) | Same controller as Krak and same deletion channel in practice, but acceptance of the Krak-branded PDF for the DGS brand is **INTERPRETATION**; no DGS-branded PDF found; operator-sourced data may reappear; advertiser data excluded |
| `dk-paqle` | Paqle | Paqle ApS (Unifiers ApS) | Guided manual: `gdpr@paqle.com` shown as unverified manual-only | — | None (`gdpr@paqle.com` **unverified**, manual-only) | No self-service; editorial corrections process may be narrower than Art. 17; data aggregated from public web/media may reappear; whether its database is a notified media database is unverified; policy page JS-rendered and address not re-confirmed on 2027-01-01 |
| `dk-proff` | Proff | Proff ApS (Enento Group Plc) | **Email** `proff@proff.dk` (verified) | — | Verified | Applies to business role holders/owners (CVR data), not general private individuals or private phone numbers; company profiles cannot be removed while active in CVR; no dedicated removal form; data from CVR/Risika may reappear |
| `dk-findvirk` | Findvirk | DanskAdresseAPI (CVR 41892358), independent | Guided manual: free removal form <https://findvirk.dk/fjern-data> | — | None (no email route published) | CVR-sourced; removes only Findvirk's copy (and DanskCVRAPI's); data remains in the official CVR register; covers CVR-derived personal/role data, not phone-directory listings; may reappear after future CVR updates |

### Why Findvirk replaced 118.dk

**118.dk is closed** and is not a live removal target: Nuuday A/S (TDC Group)
closed the 118 telephone service on 1 January 2026 and the 118.dk website on
28 February 2026 (Nuuday press release,
<https://via.ritzau.dk/pressemeddelelse/14704410/nummeroplysningstjenesten-118-lukkes-den-1-januar-2026>,
recorded in `research/03-denmark-services.md`). The homepage displays only
"118.dk er lukket". Historical data roles of 118/TDC 118 were in the
directory-data chain rather than a live opt-out channel; no successor service
was found from official sources.

**Findvirk** (`findvirk.dk`) was selected as the fifth Danish MVP entry
because it has a live, free, official removal form (`/fjern-data`) requiring
only name and email (no CPR number or ID copy), a live privacy policy naming
an independent controller (CVR 41892358), and a documented 30-day response
time. Its removal also applies to its CVR data source DanskCVRAPI. Details in
`research/03-denmark-services.md` ("Replacement for 118.dk", verified
2027-01-01).

## United States

| ID | Service | Operator | Primary pathway | Other routes | Email sending | Key limitations |
|---|---|---|---|---|---|---|
| `us-whitepages` | Whitepages | Whitepages, Inc. | **Email** `privacyrequest@whitepages.com` (verified) | Opt-out tool <https://www.whitepages.com/privacy/consumer-rights> (phone number required; up to 15 days) | Verified | Suppression of contact information only; cannot remove third-party sources (court, voter, property records); data may reappear; 411.com coverage unverified; marketing unsubscribe is separate |
| `us-spokeo` | Spokeo | Spokeo, Inc. | **Email** `privacy@spokeo.com` (verified) | Per-listing opt-out <https://www.spokeo.com/optout> (email confirmation; 24–48 h) | Verified | Each listing must be requested separately; data may reappear; Thatsthem has a separate opt-out; court records only removable with expungement/sealing; public information treated as outside state privacy laws (voluntary tool) |
| `us-beenverified` | BeenVerified | BeenVerified, LLC (The Lifetime Value Co.) | **Email** `privacy@beenverified.com` (verified) | Opt-out tool <https://beenverified.com/svc/optout/search/optouts> (email confirmation; ~24 h; 403 to automated fetch) | Verified | Removal only from BeenVerified people-search results; sister brands (PeopleLooker, NeighborWho, Ownerly) have separate forms; opt-out pages 403 to automated fetch; public-record data generally outside state privacy statutes |
| `us-peoplefinders` | PeopleFinders | PeopleFinders, LLC | Guided manual: opt-out form <https://www.peoplefinders.com/opt-out> or phone (877) 551-9688 | — | **No email accepted** (PeopleFinders refuses email/fax/mail opt-outs; `customercare@peoplefinders.com` is not an opt-out channel) | Suppression only on PeopleFinders.com databases; cannot remove third-party/source records; may reappear; opt-out form returned HTTP 403 to automated fetching; separate from PeopleConnect ("peoplefinder.com" singular is a PeopleConnect brand) |
| `us-intelius` | Intelius | Intelius, LLC (The Control Group Media Company LLC dba PeopleConnect) | Guided manual: PeopleConnect Suppression Center <https://suppression.peopleconnect.us/> | Shared with TruthFinder, Instant Checkmate and US Search (`aliases`: `truthfinder`, `instantcheckmate`, `ussearch`) | None (no opt-out email documented) | Covers only Public Data from a name search on PeopleConnect people-search sites — not phone/address/email searches, Classmates.com, user data or third-party sources; multiple records may need separate requests; ownership above PeopleConnect unverified; public-record suppression largely voluntary |

## Shared endpoints and deduplication

- **Krak and De Gule Sider** share the same controller (Krak A/S) and the
  same email endpoint `Privacy@krak.dk` (currently **unverified** and
  manual-only). Dedup is per `(profile, endpoint, request type)`, so they do
  not produce duplicate email; the registry also gives both entries the same
  `canonical_id` (`dk-krak`).
- **Intelius, TruthFinder, Instant Checkmate and US Search** share the
  PeopleConnect Suppression Center (`suppression.peopleconnect.us`); Intelius
  carries the other brands as aliases.
- **PeopleFinders is not PeopleConnect.** PeopleFinders, LLC (plural, no
  shared suppression tool) is a different operator from PeopleConnect
  (`peoplefinder.com`, singular).
- US services each have their own opt-out route; no shared endpoint was found
  for Whitepages, Spokeo or BeenVerified (BeenVerified's sister brands have
  separate forms).

## Email-capable routes (verified)

Only these six email endpoints are `verified: true` and eligible for
`--send`: `gdpr@ratsit.se`, `info@merinfo.se`, `proff@proff.dk`,
`privacyrequest@whitepages.com`, `privacy@spokeo.com`,
`privacy@beenverified.com`. Everything else — including `Privacy@krak.dk`
(Krak/DGS) and `gdpr@paqle.com` (Paqle), which remain **unverified** — is
guided manual only. Most removals are ultimately manual (BankID, MitID, web
forms or email-confirmation links).

## Re-verification

Registry data ages. Each service shows `last_verified`; propose re-verification
following [CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md). Note in
particular the Ratsit utgivningsbevis expiry (2027-04-27) and the appeal status
of IMY's November 2026 decisions.
