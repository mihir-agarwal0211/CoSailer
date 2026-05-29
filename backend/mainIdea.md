# CoSailor -- Roofing Sales Intelligence Platform

## The Problem
A roofing distributor's sales reps have no way to know which contractors to call, in what order, or what to say. They're flying blind across a territory of hundreds of potential accounts.

## The Solution
An AI-powered sales intelligence dashboard that turns a public directory of roofing contractors into a prioritized, pitch-ready lead list.

## How It Works

```
GAF public contractor directory (zip 10013, 25mi radius)
        ↓
Scrape contractor data (name, location, phone, certification tier, reviews)
        ↓
Perplexity API -- research each contractor on the web
(owner name, years in business, recent activity)
        ↓
OpenAI API -- synthesize everything into a sales brief
(priority score, what to pitch, talking points)
        ↓
Sales rep opens dashboard, sees ranked leads, clicks one, knows exactly what to say
```

## The Three Players

- **GAF** -- manufactures shingles, publishes a directory of all certified contractors
- **Roofing Distributor** -- our client, buys shingles from GAF, sells to contractors
- **Roofing Contractors** -- the leads, buy materials from distributors, install on houses

## Why GAF Data

Every contractor listed on GAF is already a certified GAF buyer. The distributor wants to sell materials to these exact people. GAF has done the qualification for us -- we just need to find, rank, and research them.

## The Core Product

A two-panel dashboard:
- **Left panel** -- lead list, sortable and filterable by certification tier, priority score, location
- **Right panel** -- full lead detail with an AI-generated sales brief telling the rep who to call, why, and what to say

## Why Two APIs

- **Perplexity** has live web search -- it can find real information about a specific company right now
- **OpenAI** is better at synthesis -- taking all that research and turning it into a coherent, actionable sales brief
- Together: Perplexity researches, OpenAI coaches

## End Goal

A sales rep opens this tool in the morning, sees their top 10 leads ranked by priority, clicks one, reads a 4-sentence AI brief tailored to that contractor, and picks up the phone already knowing what to say.

That is the entire product.

## Stack (high level)

- Python backend for scraping and enrichment pipeline
- SQLite for demo, Postgres-ready for production
- FastAPI to serve data to the frontend
- React for the dashboard UI

## What Impresses the Evaluators

1. Quality of the AI-generated sales briefs -- read them carefully, they should be specific and useful
2. UI polish -- clean, intuitive, not generic
3. Evidence of thinking about scale -- even if not fully built, describe how it would grow