# LLM Summary: Are there features from other satellite tools that you wish this site had?

Generated: 2026-05-28T09:21:28.339264+00:00

Model: `anthropic/claude-sonnet-4-6`

Non-empty answers summarized: 35

## Summary

Of the 35 non-empty responses, the dominant sentiment is satisfaction with the site's current simplicity and lightweight design—many respondents explicitly said 'No' or 'Keep it simple.' A meaningful subset, however, identified concrete feature gaps: API access, satellite pass prediction or live tracking maps, frequency/mode information, and usability improvements like geolocation-based grid detection and better filtering. Responses skew toward preservation of simplicity, with feature requests framed as enhancements rather than overhauls.

## Recurring Themes

- Explicit satisfaction with current simplicity and desire to keep it as-is (responses 2, 5, 15, 21, 36, 63)
- Request for an API or programmatic access to satellite status data (responses 10, 56)
- Interest in satellite pass prediction or live tracking/map features to provide context for submitted reports (responses 14, 60, 67)
- Desire for frequency and mode information or filtering (responses 9, 23, 59)
- Geolocation or map-based features, including showing reporter locations or auto-detecting grid square (responses 3, 6, 67)

## Notable Minority Views

- Response 58 suggests satellite names should link to locally generated info popups rather than external sites, implying dissatisfaction with the current link-out approach without rejecting simplicity.
- Response 14 frames pass prediction not as a tracking feature but as a data-validation tool to verify report plausibility—a distinct, moderation-oriented use case.
- Response 21 explicitly raises maintainer burden as a constraint on new features, a perspective absent from all other responses.
- Response 26 requests a minor UI layout change (moving the Submit Report element) rather than a new feature.

## Product Implications

- An authenticated or public read API would serve at least two respondents directly and likely a broader technically-oriented user base not captured in this sample.
- A geolocation helper for grid-square autofill on the report submission form could reduce friction without adding visual complexity.
- Satellite pass context (even a simple external link per satellite) could serve both casual users checking activity and potential moderators validating reports.
- A dropdown or URL-parameter filter for satellite mode (FM/SSB/digital) with bookmarkable state is a low-footprint feature that could improve return-visit utility.
- Any new features should be evaluated against maintainer capacity, as at least one respondent flagged this as a real constraint (response 21).

## Suggested Follow-Up Questions

- What specific data fields or endpoints would an API need to expose to be useful for your workflow?
- Would pass prediction need to be built-in, or would a well-placed link to an external tool (e.g., HeavensAbove, SatNOGS) satisfy the need?
- How important is displaying local time vs. UTC, and would a user-selectable toggle meet that need?
- Would a lightweight frequency/mode filter (e.g., FM/SSB/digital dropdown) be useful enough to justify added interface complexity?
- What maintainability constraints exist that would prevent adding community-requested features?

## Representative Response IDs

2, 5, 10, 14, 21, 56, 58, 60, 9

## Caveats

- Sample size is 35 non-empty responses; many are one-word negatives ('No', 'N/A') that confirm satisfaction but provide no detail, limiting depth of analysis.
- The survey audience is self-selected AMSAT users; views of less-engaged or non-returning users are not represented.
- Some responses are ambiguous (e.g., response 46 is just '1', response 24 is 'nee'—likely Dutch for 'no') and were treated as non-substantive.
- Response 53 explicitly disclaims sufficient experience to answer, reducing the effective sample further.
- Feature requests are sparse and varied; no single requested feature has strong numerical support, so prioritization based on this data alone would be premature.
