# AMSAT Status Page User Survey Summary

Analyzed 68 non-empty responses from the public survey response sheet. 30 respondents provided optional follow-up contact information; contact details are redacted from processed outputs.

## Sources

- Status page: https://amsat.org/status/
- Questions/form: https://forms.gle/hWmtAt52ALpvhFU29
- Responses: https://docs.google.com/spreadsheets/d/1NS1K2VylokLPPBWOb-JR-cIQQQtQFcM2qg4Rdv6WpgA/edit?usp=sharing

## Method

The theme table is provisional. Themes are loaded from `config/theme_codebook.csv`, matched with seed terms, and backed by redacted coded excerpts in `data/processed/response_theme_codes.csv`. Unmatched excerpts are written to `data/processed/review_excerpts_uncoded.csv` so the codebook can be revised from the responses rather than locked to the first taxonomy.

## Working Product Hypotheses

1. Filtering is a strong candidate, especially mode/type filters such as FM, linear/SSB, digi, and SSTV.
2. Mobile report-detail interaction and dense status rows deserve review.
3. A low-clutter default view may help, provided the all-satellites view remains available.
4. Colors and spacing should be evaluated together because respondents describe both as scanability issues.
5. Report validation and submission context appear as a smaller but actionable quality-control theme.

## Provisional Coded Themes

| Theme | Responses |
|---|---:|
| Keep simple or no major change | 17 |
| Filter by satellite type/mode | 16 |
| Satellite metadata frequencies modes | 12 |
| Layout readability | 9 |
| Status colors | 9 |
| Maps pass predictions or location | 7 |
| Report history and callsigns | 6 |
| Mobile usability | 5 |

## Device Distribution

| Device | Responses |
|---|---:|
| Desktop or laptop | 49 |
| Phone (in the field) | 8 |
| Phone (in the shack) | 7 |
| Tablet | 4 |

## Visit Frequency

| Frequency | Responses |
|---|---:|
| Multiple times a day | 42 |
| About once a day | 12 |
| A few times a week | 11 |
| A few times a month | 3 |

## Notes

A response can count toward multiple themes, so totals do not sum to the number of responses. Treat the table as a review queue, not as final survey truth. Review the coded excerpts, uncoded excerpts, and candidate terms before making final product decisions.
