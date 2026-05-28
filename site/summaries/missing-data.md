---
title: Missing Data
---

```js
const item = await FileAttachment("../data/llm_summaries/can-you-think-of-data-we-should-be-collecting-that-we-are-not.xhigh.json").json();
const summary = item.summary;
```

# Can you think of data we should be collecting that we are not?

${summary.summary}

${html`<p><em>${summary.response_count} answers. Model: <code>${item.model}</code>; reasoning: <code>${item.reasoning_effort ?? "default"}</code>.</em></p>`}

## Recurring Themes

${html`<ul>${summary.recurring_themes.map((theme) => html`<li>${theme}</li>`)}</ul>`}

## Product Implications

${html`<ul>${summary.product_implications.map((item) => html`<li>${item}</li>`)}</ul>`}

## Notable Minority Views

${html`<ul>${summary.notable_minority_views.map((item) => html`<li>${item}</li>`)}</ul>`}

## Suggested Follow-Up Questions

${html`<ul>${summary.suggested_follow_up_questions.map((item) => html`<li>${item}</li>`)}</ul>`}

## Caveats

${html`<ul>${summary.caveats.map((item) => html`<li>${item}</li>`)}</ul>`}

## Representative Response IDs

${summary.representative_response_ids.join(", ")}
