# eBay WebSocket Exploration for Crane Monorepo

## Context

This document explores potential WebSocket and real-time data connection strategies
for eBay integration within the crane-monorepo allocation platform.

## Current Architecture

The crane platform monitors eBay for underpriced hardware (GPUs, DRAM, networking,
storage) using a microservices architecture:

- **crane-feed** (Python): Polls eBay via Countdown API every 5 minutes, publishes
  listing events to Redis Streams
- **crane-engine** (Python): Subscribes to feed events, runs price-threshold signals
  through allocation gates, publishes order intents
- **crane-manager** (Python): API layer for managing search terms and strategies
- **market-data-service** (Scala): Streams Alpaca options data via WebSocket + REST
  into Redis — provides the proven real-time streaming pattern
- **crane-shared** (Python): Shared models, Redis client, EventBus

## eBay Real-Time API Landscape

### What eBay Offers (No Public WebSocket API)

eBay does **not** provide a public WebSocket API. Available mechanisms:

1. **Commerce Notification API (Webhooks)** — HTTP POST push notifications
   - `AUCTION_ACTIVITY` — bidding events
   - `ORDER_CONFIRMATION` — checkout completed
   - `OFFER_ACTIVITY` — offer/counter-offer events
   - `ITEM_MARKED_SHIPPED`, `FEEDBACK_RECEIVED`, etc.
   - Requires HTTPS endpoint + ECDSA signature verification

2. **Platform Notifications (Legacy Trading API)** — SOAP/XML push for listing end,
   bid price changes, item sold events

3. **REST Polling APIs** — `GetSellerEvents`, Browse API, `getBidding`

## Proposed Strategies

### Strategy 1: eBay Webhook Receiver → Redis Stream Bridge (Recommended First Step)

A lightweight service that receives eBay Commerce Notification API pushes and
converts them to Redis Stream events.

```
eBay Notification API → HTTPS webhook endpoint → Redis Streams → crane-engine
```

- Near-real-time for supported event types
- `AUCTION_ACTIVITY` for auction monitoring, `OFFER_ACTIVITY` for offers
- Requires eBay OAuth app tokens + publicly reachable HTTPS endpoint
- Fits existing architecture: crane-engine already subscribes to Redis Streams

### Strategy 2: High-Frequency Countdown API Polling

Increase polling frequency from 5 minutes to 30-60 seconds:

- Diff results against Redis state to detect new/removed/price-changed listings
- Publish change events to Redis Streams
- Reuses the `OptionsStreamPoller` pattern (WebSocket + supplementary REST polling)
- Trade-off: higher API costs vs. lower latency

### Strategy 3: Browser WebSocket Proxy (Fragile, Advanced)

eBay auction pages use internal WebSocket connections for real-time bid updates.
A headless browser could intercept these frames:

- Open auction listing pages via Playwright/Puppeteer
- Intercept internal WebSocket frames for bid updates
- Forward parsed events to Redis Streams
- Fragile (depends on eBay frontend internals), but provides true real-time auction data

### Strategy 4: Hybrid Webhooks + Accelerated Polling

Combine Strategies 1 and 2:

- Use eBay webhooks for event-driven triggers
- When a webhook fires, immediately trigger a targeted Countdown API poll
- Near-real-time responsiveness without continuous high-frequency polling costs

## Reusable Patterns from Existing Codebase

- `OptionsStreamClient.scala` — WebSocket client with reconnection, exponential
  backoff, binary message parsing, auth flow
- `EventBus` (Redis Streams) — Pub/sub between services
- `CountdownEbayPoller` — Listing dedup, sold detection, price filtering
- `GatePipeline` + `PriceThresholdSignaler` — Event-driven processing pipeline

## Recommendation

Start with **Strategy 1** (eBay Webhook Receiver) for genuine real-time events,
particularly `AUCTION_ACTIVITY`. Simultaneously increase Countdown API polling
frequency (**Strategy 2**) from 5 minutes to 30-60 seconds for Buy-It-Now listings.

The market-data-service Scala WebSocket patterns are directly reusable for either
approach.
