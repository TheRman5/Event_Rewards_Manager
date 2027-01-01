# Privacy and security plan

- Explicit in-app permission explanation before foreground/background location access. Collect only for events requiring consent, and stop afterward.
- iOS/Android background and precise location behavior varies; test in native development builds on real devices. A student must be informed of non-guaranteed tracking and appeal/override process.
- Treat GPS readings as uncertain, susceptible to spoofing and occasional failure. Validate server-side polygon containment and accuracy. Maintain short retries for poor accuracy and connectivity, not trustworthy outside readings.
- Store all privileged secrets server-side; public Supabase anon/publishable keys are allowed in clients only alongside correct RLS.
- JWT validation via provider JWKS, strict algorithm/issuer/audience, plus server-side role check.
- All sensitive tables have RLS enabled, and no direct student writes to point transactions, check schedules, location samples or audit logs.
- Audit every override including actor, reason, before/after; build transactional override service before opening admin UI for that operation.
- Encrypt in transit, avoid logging raw coordinates, use rate limiting and scoped database credentials before production.
- Retain raw GPS coordinates for a short period (proposed 7 days), then delete with a tested server job. Include a published privacy policy, consent withdrawal, account deletion workflow and university legal review if applicable.
- Configure GitHub Actions secret scanning and review dependency advisories.

**Not production hardened**: the scaffold lacks complete background location, automatic award worker, anti-spoofing measures, rate limits and final security review.
