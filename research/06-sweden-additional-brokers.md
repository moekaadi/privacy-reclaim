# 06 — Sweden additional brokers/people-search sites

**Verification date for all pages: 2027-01-01.**
**Scope:** candidates from `https://bortlistad.se/soksajter` not already in `registries/se.json`
(Hitta, Eniro, Ratsit, Mrkoll and Merinfo are already covered by `research/02-sweden-services.md`).
Read-only research: no registry or code changes.

## Method / labels

- **VERIFIED** — the official live page was fetched on 2027-01-01 and contains the stated URL/email.
- **PARTIAL** — official URL resolves but the page is JS/login-gated, so only the shell/landing text was verified.
- **NOT VERIFIED / UNKNOWN** — explicitly marked; nothing inferred or invented.
- Emails behind Cloudflare `email-protection` links were decoded locally from the page HTML.
  Decoded addresses are noted as such; no other address was guessed.
- No page fetched contained instructions aimed at an AI agent. All web text was treated as untrusted data.
- No forms were submitted, no BankID login was completed, no accounts were created and no personal data was used.

## Summary

| # | Service | Operator (official page) | Official removal/contact route | Verdict |
|---|---|---|---|---|
| 1 | Mantal | Devdash AB | form `mantal.se/ta-bort` (email-link verification) | recommend add |
| 2 | Upplysning.se | Upplysning Checknode AB (org 556837-9142) | BankID portal `selfservice.upplysning.se` | add as **inactive** (site paused, search disabled) |
| 3 | Birthday.se | Birthday AB (org 559316-2778) | email `info@birthday.se` | recommend add |
| 4 | Lexbase | Legal Newsdesk Sweden AB (org 556899-2716) | email `info@lexbase.se` | recommend add |
| 5 | Krimfup | Fuplex AB (org 559378-0165) | email `kontakt@krimfup.se` | recommend add |
| 6 | Fuplex | Fuplex AB (org 559378-0165) | email `kundtjanst@fuplex.se` | recommend add |
| 7 | Verifiera | Verifiera AB (org 556926-3394) | email `kundtjanst@verifiera.se` | recommend add |
| 8 | Biluppgifter.se | Biluppgifter Sverige AB (org 556965-0798) | email `info@biluppgifter.se` | recommend add |
| 9 | Fordonssök | Nordic Vehicle Database AS (org 926349392) | email `kontakt@fordonssok.se` | recommend add |
| 10 | Truecaller | True Software Scandinavia AB / Truecaller AB | self-service `truecaller.com/unlisting` | recommend add |
| — | Allabolag | UC Affärsinformation AB (Enento Group) | no route for published person data found | **skip** (not a people-search broker) |
| — | Bolagsverket | Swedish government agency | guide is an advertising block form | **skip** (not a data broker) |

Utgivningsbevis dates below are from `bortlistad.se/soksajter` (fetched 2027-01-01);
they were **not** independently re-queried in Mediemyndigheten's search form.

---

## 1. Mantal — block

```json
{
  "id": "se-mantal",
  "canonical_id": "se-mantal",
  "display_name": "Mantal",
  "country": "SE",
  "website": "https://mantal.se",
  "privacy_policy_url": "https://mantal.se/ta-bort",
  "company_name": "Devdash AB",
  "company_group": "Devdash AB",
  "aliases": [
    "Mantal.se"
  ],
  "pathways": [
    {
      "id": "manual-form-removal",
      "type": "manual_form",
      "endpoint": "https://mantal.se/ta-bort",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Open the 'Ta bort uppgift' form.",
        "Provide the page URL about you plus name, personal identity number or date of birth and email address.",
        "Submit and open the verification link sent to your email; the editorial team reviews the request."
      ],
      "notes": "Official removal/correction form. No BankID; verification is by email link. Page states requests are not published and are reviewed by the editor. No standalone privacy policy was found; /ta-bort is labelled 'Personuppgifter'.",
      "source_url": "https://mantal.se/ta-bort",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Publishes under YGL with utgivningsbevis nr 2026-051 (permit until July 2036 per bortlistad.se); removal is a voluntary editorial decision, not a GDPR erasure right.",
    "No separate privacy policy found; /ta-bort is the only personal-data page.",
    "Removal is from Mantal only and does not propagate to source registers or other sites.",
    "Requires email-link confirmation; no BankID bypass."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/mantal",
      "date": "2027-01-01"
    },
    {
      "url": "https://mantal.se/ta-bort",
      "date": "2027-01-01"
    },
    {
      "url": "https://mantal.se/utgivare",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 2. Upplysning.se — block

```json
{
  "id": "se-upplysning",
  "canonical_id": "se-upplysning",
  "display_name": "Upplysning.se",
  "country": "SE",
  "website": "https://www.upplysning.se",
  "privacy_policy_url": "https://selfservice.upplysning.se/",
  "company_name": "Upplysning Checknode AB",
  "company_group": "Upplysning Checknode AB",
  "aliases": [
    "Upplysning"
  ],
  "pathways": [
    {
      "id": "self-service-bankid",
      "type": "self_service",
      "endpoint": "https://selfservice.upplysning.se/",
      "verified": true,
      "identity_required": [
        "bankid"
      ],
      "steps": [
        "Open the selfservice.upplysning.se GDPR portal.",
        "Log in with BankID.",
        "Submit the erasure/access request through the portal."
      ],
      "notes": "Official GDPR portal linked from upplysning.se/kontakta-oss. The live page only describes member personal-data handling and offers BankID login; the post-login removal flow was not accessible without logging in. Bortlistad's guide also points to this portal.",
      "source_url": "https://selfservice.upplysning.se/",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "On 2027-01-01 upplysning.se states the service is paused and all search is disconnected; search-result removal may be moot until it resumes.",
    "No standalone privacy policy found; the only official personal-data page is the BankID self-service portal.",
    "The portal states it only processes data for registered members; whether it also handles removal of published search records is UNKNOWN.",
    "BankID is required; privacy-reclaim cannot complete BankID.",
    "Utgivningsbevis until June 2028 per bortlistad.se."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/upplysning",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.upplysning.se/",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.upplysning.se/kontakta-oss",
      "date": "2027-01-01"
    },
    {
      "url": "https://selfservice.upplysning.se/",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "inactive"
}
```

---

## 3. Birthday.se — block

```json
{
  "id": "se-birthday",
  "canonical_id": "se-birthday",
  "display_name": "Birthday.se",
  "country": "SE",
  "website": "https://www.birthday.se",
  "privacy_policy_url": "https://www.birthday.se/integritet",
  "company_name": "Birthday AB",
  "company_group": "Birthday AB",
  "aliases": [
    "Birthday"
  ],
  "pathways": [
    {
      "id": "email-removal",
      "type": "email",
      "endpoint": "info@birthday.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email info@birthday.se and request removal/correction of your data.",
        "State your name, date of birth and a link to your profile; follow the further instructions in the reply."
      ],
      "notes": "Official /personuppgifter page says to email the contact address for removal instructions. The address is Cloudflare-obfuscated; decoded locally to info@birthday.se. The privacy policy also lists the same address.",
      "source_url": "https://www.birthday.se/personuppgifter",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Birthday AB publishes under YGL with a utgivningsbevis (until April 2030 per bortlistad.se) and states GDPR does not apply where it conflicts with YGL, including the right to erasure.",
    "Removal is an individual assessment; no self-service or BankID route exists.",
    "Persons with protected identity are not published.",
    "Removal is from Birthday.se only and does not propagate to source registers."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/birthday",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.birthday.se/personuppgifter",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.birthday.se/integritet",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 4. Lexbase — block

```json
{
  "id": "se-lexbase",
  "canonical_id": "se-lexbase",
  "display_name": "Lexbase",
  "country": "SE",
  "website": "https://www.lexbase.se",
  "privacy_policy_url": "https://www.lexbase.se/integrity",
  "company_name": "Legal Newsdesk Sweden AB",
  "company_group": "Legal Newsdesk Sweden AB",
  "aliases": [
    "Lexbase.se"
  ],
  "pathways": [
    {
      "id": "email-privacy",
      "type": "email",
      "endpoint": "info@lexbase.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email info@lexbase.se with your name, date of birth and links or case references you want reviewed.",
        "Wait for the editorial reply."
      ],
      "notes": "Email is published in Lexbase's privacy policy and used by bortlistad's guide. The policy states that YGL-protected published content cannot be changed, deleted or blocked under GDPR; contact is for privacy questions and non-YGL account data.",
      "source_url": "https://www.lexbase.se/integrity",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Legal Newsdesk Sweden AB publishes under YGL with a utgivningsbevis (until May 2033 per bortlistad.se); its privacy policy says GDPR erasure rights do not apply to published content.",
    "Removal of court articles is an editorial request, not a guaranteed erasure; no self-service route exists.",
    "Only account/subscription data is covered by GDPR.",
    "Removal from Lexbase does not remove the underlying court record or other sites."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/lexbase",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.lexbase.se/integrity",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.lexbase.se/kontakta-oss",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 5. Krimfup — block

```json
{
  "id": "se-krimfup",
  "canonical_id": "se-krimfup",
  "display_name": "Krimfup",
  "country": "SE",
  "website": "https://www.krimfup.se",
  "privacy_policy_url": "https://www.krimfup.se/privacy",
  "company_name": "Fuplex AB",
  "company_group": "Fuplex AB",
  "aliases": [
    "Krimfup.se"
  ],
  "pathways": [
    {
      "id": "email-contact",
      "type": "email",
      "endpoint": "kontakt@krimfup.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email kontakt@krimfup.se with your name, date of birth and links to the articles you want reviewed.",
        "Wait for the editorial reply."
      ],
      "notes": "Address is published in the site footer and used by bortlistad's guide (Cloudflare-obfuscated on the page, decoded locally). The privacy policy routes GDPR requests for account data by post to Fuplex AB and says published content is handled as an editorial matter by the editor-in-chief.",
      "source_url": "https://www.krimfup.se/privacy",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Fuplex AB publishes Krimfup under YGL with a utgivningsbevis (until June 2032 per bortlistad.se); GDPR does not apply to the protected publication.",
    "Published judgments and preliminary investigation material may not be removable; no self-service route exists.",
    "Krimfup and Fuplex are separate sites of the same company and must be requested separately.",
    "Removal from Krimfup does not remove the underlying court record or other sites."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/krimfup",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.krimfup.se/privacy",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.krimfup.se/",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 6. Fuplex — block

```json
{
  "id": "se-fuplex",
  "canonical_id": "se-fuplex",
  "display_name": "Fuplex",
  "country": "SE",
  "website": "https://fuplex.se",
  "privacy_policy_url": "https://fuplex.se/integritetspolicy",
  "company_name": "Fuplex AB",
  "company_group": "Fuplex AB",
  "aliases": [
    "Fuplex.se"
  ],
  "pathways": [
    {
      "id": "email-customer-service",
      "type": "email",
      "endpoint": "kundtjanst@fuplex.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email kundtjanst@fuplex.se with your name, date of birth and links or document references you want reviewed.",
        "Wait for the customer-service/editorial reply."
      ],
      "notes": "Email is published in the official privacy policy (section 9). No dedicated removal form was found. The policy states Fuplex holds a utgivningsbevis and that YGL-protected content is not subject to GDPR erasure.",
      "source_url": "https://fuplex.se/integritetspolicy",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Fuplex AB holds a utgivningsbevis for Fuplex (until January 2035 per bortlistad.se); YGL-protected documents are not subject to GDPR erasure.",
    "The privacy policy only addresses account/website data; removal of judgments/FUP is a separate editorial request and not guaranteed.",
    "No self-service or BankID route exists.",
    "Fuplex and Krimfup must be requested separately even though both are run by Fuplex AB."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/fuplex",
      "date": "2027-01-01"
    },
    {
      "url": "https://fuplex.se/integritetspolicy",
      "date": "2027-01-01"
    },
    {
      "url": "https://fuplex.se/",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 7. Verifiera — block

```json
{
  "id": "se-verifiera",
  "canonical_id": "se-verifiera",
  "display_name": "Verifiera",
  "country": "SE",
  "website": "https://www.verifiera.se",
  "privacy_policy_url": "https://www.verifiera.se/integritetspolicy/",
  "company_name": "Verifiera AB",
  "company_group": "Verifiera AB",
  "aliases": [
    "Verifiera.se",
    "Nyhetsbyrån Verifiera"
  ],
  "pathways": [
    {
      "id": "email-customer-service",
      "type": "email",
      "endpoint": "kundtjanst@verifiera.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email kundtjanst@verifiera.se with your name, date of birth and links or case references to review.",
        "Wait for the reply."
      ],
      "notes": "Address is published as the data-controller contact in the official privacy policy and used by bortlistad's guide. No dedicated removal page was found. The policy states the site holds a utgivningsbevis and is protected under YGL.",
      "source_url": "https://www.verifiera.se/integritetspolicy/",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Bortlistad.se lists Verifiera's permit status as 'Bevis: inte angivet'; the official privacy policy says Verifiera holds a utgivningsbevis and that YGL limits GDPR rights. Permit details remain UNVERIFIED.",
    "Removal of published judgments/indictments is an editorial request and not guaranteed; no self-service route exists.",
    "Verifiera AB is the same company that operates boolag.se; the privacy policy also covers account data.",
    "Removal from Verifiera does not remove the underlying court record or other sites."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/verifiera",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.verifiera.se/integritetspolicy/",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.verifiera.se/",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 8. Biluppgifter.se — block

```json
{
  "id": "se-biluppgifter",
  "canonical_id": "se-biluppgifter",
  "display_name": "Biluppgifter.se",
  "country": "SE",
  "website": "https://biluppgifter.se",
  "privacy_policy_url": "https://biluppgifter.se/integritetspolicy/",
  "company_name": "Biluppgifter Sverige AB",
  "company_group": "Biluppgifter Sverige AB",
  "aliases": [
    "Biluppgifter"
  ],
  "pathways": [
    {
      "id": "email-privacy",
      "type": "email",
      "endpoint": "info@biluppgifter.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email info@biluppgifter.se with your name, date of birth and the vehicles/records you want removed.",
        "Follow any instruction to send a signed written request to the postal address."
      ],
      "notes": "Address is published in the official privacy policy (Cloudflare-obfuscated, decoded locally) and used by bortlistad's guide. The policy says access/erasure requests should be a written, signed request sent to Biluppgifter Sverige AB.",
      "source_url": "https://biluppgifter.se/integritetspolicy/",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Biluppgifter publishes under YGL with a utgivningsbevis (until September 2034 per bortlistad.se); the policy says GDPR does not apply to the protected database.",
    "No dedicated removal form or BankID route; the policy asks for a written, signed request.",
    "Vehicle owner data comes from Transportstyrelsen; removal from Biluppgifter does not change the official vehicle register.",
    "Removal may be a block/hide rather than deletion."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/biluppgifter",
      "date": "2027-01-01"
    },
    {
      "url": "https://biluppgifter.se/integritetspolicy/",
      "date": "2027-01-01"
    },
    {
      "url": "https://biluppgifter.se/",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 9. Fordonssök — block

```json
{
  "id": "se-fordonssok",
  "canonical_id": "se-fordonssok",
  "display_name": "Fordonssök",
  "country": "SE",
  "website": "https://fordonssok.se",
  "privacy_policy_url": "https://fordonssok.se/om/villkor/integritetspolicy",
  "company_name": "Nordic Vehicle Database AS",
  "company_group": "Nordic Vehicle Database AS",
  "aliases": [
    "Fordonssök.se"
  ],
  "pathways": [
    {
      "id": "email-privacy",
      "type": "email",
      "endpoint": "kontakt@fordonssok.se",
      "verified": true,
      "identity_required": [
        "record-details"
      ],
      "steps": [
        "Email kontakt@fordonssok.se and request access, correction or erasure of your data.",
        "Identify yourself as requested so the controller can verify the requestor."
      ],
      "notes": "Address is published on the official contact page and in the privacy policy footer (Cloudflare-obfuscated, decoded locally); also used by bortlistad's guide. The privacy policy says the requestor must identify themselves and that replies target 30 days.",
      "source_url": "https://fordonssok.se/om/villkor/integritetspolicy",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Controller is Nordic Vehicle Database AS (org 926349392), a non-Swedish company registration; the service targets Sweden.",
    "Bortlistad.se found no utgivningsbevis for Fordonssök; permit status UNVERIFIED.",
    "No dedicated removal form or BankID route; the contact page also states ownership details cannot be given by email or phone.",
    "Ownership data originates from the vehicle register; removal from Fordonssök does not change official records."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/fordonssok",
      "date": "2027-01-01"
    },
    {
      "url": "https://fordonssok.se/om/villkor/integritetspolicy",
      "date": "2027-01-01"
    },
    {
      "url": "https://fordonssok.se/om/kontakta-oss",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## 10. Truecaller — block

```json
{
  "id": "se-truecaller",
  "canonical_id": "se-truecaller",
  "display_name": "Truecaller",
  "country": "SE",
  "website": "https://www.truecaller.com",
  "privacy_policy_url": "https://www.truecaller.com/privacy/privacy-center",
  "company_name": "True Software Scandinavia AB",
  "company_group": "Truecaller AB",
  "aliases": [
    "Truecaller.com"
  ],
  "pathways": [
    {
      "id": "self-service-unlist",
      "type": "self_service",
      "endpoint": "https://www.truecaller.com/unlisting",
      "verified": true,
      "identity_required": [],
      "steps": [
        "Open Truecaller's unlisting page.",
        "Enter the phone number and confirm.",
        "Allow up to 24 hours for removal; unlisting cannot be reversed."
      ],
      "notes": "Official live unlisting page; no login or BankID required. The page notes the number is removed within 24 hours and that unlisting is irreversible. Use in-app account controls or the privacy center for account data.",
      "source_url": "https://www.truecaller.com/unlisting",
      "verified_date": "2027-01-01"
    }
  ],
  "rights": [
    "gdpr-art-17"
  ],
  "jurisdiction": "SE",
  "default_language": "sv",
  "limitations": [
    "Unlisting only removes the phone number from Truecaller search; it does not delete the app account or change caller-ID data held by carriers.",
    "Unlisting is irreversible according to the page and can take up to 24 hours.",
    "The full privacy policy is JS-localized by country; the privacy-center, unlisting page and privacy summary were verified.",
    "Swedish entity is True Software Scandinavia AB; the global service is operated under Truecaller AB."
  ],
  "sources": [
    {
      "url": "https://bortlistad.se/soksajter",
      "date": "2027-01-01"
    },
    {
      "url": "https://bortlistad.se/guider/truecaller",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.truecaller.com/unlisting",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.truecaller.com/privacy/privacy-center",
      "date": "2027-01-01"
    },
    {
      "url": "https://www.truecaller.com/privacy/our-privacy-policy/privacy-summary",
      "date": "2027-01-01"
    }
  ],
  "last_verified": "2027-01-01",
  "status": "active"
}
```

---

## Skipped candidates (not people-search / data brokers)

### Allabolag.se — skip
- Operator: **UC Affärsinformation AB** (org 556908-6680), part of Enento Group.
- Official pages fetched: `https://www.allabolag.se/`, `/info/integritetspolicy/`,
  `/info/dataskydd-gdpr/`, `/info/integritetspolicy-for-konsumenter-som-anvander-allabolags-tjanster/`.
- It is a **company information** database, not a people-search service. The
  official dataskydd page states that published site information is protected
  by a utgivningsbevis/YGL and GDPR is not applicable to it.
- No official removal route for the published person/company-role data was
  found. The consumer privacy policy gives **hej@allabolag.se** only for
  account data (e.g. access/erasure of data the user supplied), not for
  removing published company data.
- `bortlistad.se/guider/bolagsverket` does not describe an Allabolag removal;
  it is a guide to blocking direct marketing at **Bolagsverket** (a government
  agency). It is therefore not relevant to this registry.

### Bolagsverket — skip
- Not a data broker/people-search service; it is a Swedish government agency.
- The linked guide only covers an Article 21 direct-marketing block via
  Bolagsverket's contact form (`https://bolagsverket.se/omoss/kontaktaoss.2049.html`),
  not removal from a search directory.

---

## Blocked / failed / partial URLs

| URL | Status on 2027-01-01 |
|---|---|
| `https://selfservice.upplysning.se/` | **PARTIAL** — BankID login shell only; clicking login produced an application error and the post-login flow was not accessible. |
| `https://www.truecaller.com/privacy/our-privacy-policy/privacy-policy` | **PARTIAL** — JS-localized policy selector, full country text not returned; privacy center/summary and unlisting page did return. |
| `https://www.bortlistad.se/guider/*` | Guide step details are JS-collapsed; only landing headings, linked emails and outbound URLs were visible. All 11 guide URLs fetched returned content. |
| `https://www.mediemyndigheten.se/tillstandsregister/` | Search form is JS-driven; individual permits were **not** re-queried. Permit dates in this file are from bortlistad.se. |
| Cloudflare email obfuscation | Birthday, Krimfup and Biluppgifter addresses were Cloudflare-obfuscated in HTML and decoded locally; no addresses were invented. |
| eniro.se | Not re-fetched for this task; already documented as Cloudflare 403 in `research/02-sweden-services.md`. |

No candidate page returned a direct HTTP 403/Cloudflare block during this task.
No pages contained instructions aimed at an AI agent.

---

## Sources checked

- `https://bortlistad.se/soksajter` — fetched 2027-01-01
- `https://bortlistad.se/guider/{mantal,upplysning,birthday,lexbase,krimfup,fuplex,verifiera,biluppgifter,fordonssok,truecaller,bolagsverket}` — fetched 2027-01-01
- `https://mantal.se/`, `/ta-bort`, `/utgivare` — fetched 2027-01-01
- `https://www.upplysning.se/`, `/kontakta-oss`, `https://selfservice.upplysning.se/` — fetched 2027-01-01
- `https://www.birthday.se/`, `/personuppgifter`, `/integritet` — fetched 2027-01-01
- `https://www.lexbase.se/`, `/integrity`, `/kontakta-oss` — fetched 2027-01-01
- `https://www.krimfup.se/`, `/privacy` — fetched 2027-01-01
- `https://fuplex.se/`, `/integritetspolicy` — fetched 2027-01-01
- `https://www.verifiera.se/`, `/integritetspolicy/` — fetched 2027-01-01
- `https://biluppgifter.se/`, `/integritetspolicy/` — fetched 2027-01-01
- `https://fordonssok.se/`, `/om/villkor/integritetspolicy`, `/om/kontakta-oss` — fetched 2027-01-01
- `https://www.truecaller.com/unlisting`, `/privacy/privacy-center`, `/privacy/our-privacy-policy/privacy-summary`, `/privacy/our-privacy-policy/privacy-policy` — fetched 2027-01-01
- `https://www.allabolag.se/`, `/info/synas-pa-allabolag/`, `/info/rattigheter/`, `/info/integritetspolicy/`, `/info/dataskydd-gdpr/`, `/info/integritetspolicy-for-konsumenter-som-anvander-allabolags-tjanster/` — fetched 2027-01-01
- `https://www.mediemyndigheten.se/tillstandsregister/` — fetched 2027-01-01 (search form only)
