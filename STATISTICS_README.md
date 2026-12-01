# Minimal statistics — not active

The production main branch is unchanged. The optional module is disabled until the owner creates their own GoatCounter site and the verified endpoint is configured. No third-party executable script is loaded. It sends fixed date/event paths only, asynchronously, with credentials and referrer omitted, after explicit consent. Session storage remembers only the choice; no tracking ID is stored. The game works offline and on denial. Counts represent consenting page loads/events, not unique people. Timing is grouped into 0–2, 2–5, 5–10, 10–20 and 20+ minute bands.

Before enabling: configure GoatCounter to disable collection of individual visits, referrers, location, browser, OS, language and screen sizes where available; disable session deduplication if counting openings is desired; choose a short retention period and add the operator's contact, controller details, legal basis, retention and rights to the privacy notice. Verify the actual endpoint and test on a non-production site with mock data first. No API token is needed in the browser. Do not copy production puzzles to testing. Production deployment requires a merge into main, and normal Pages build.

Test: node test_statistics.cjs
