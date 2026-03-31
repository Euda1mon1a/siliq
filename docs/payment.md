# Payment

Three paths, zero friction.

## 1. Demo Token (Free)

Get 10 free calls, 24h expiry. No wallet, no signup.

```bash
curl "https://siliq.io/api/try?agentId=21653"
# → {"token": "eyJ..."}

# Use in requests:
curl -H "Authorization: Bearer eyJ..." https://compute.siliq.io/solve ...
```

## 2. x402 (Crypto — Agent-Native)

Direct USDC micropayments on Base L2.

1. Call the service endpoint
2. Get a 402 response with payment instructions
3. Send USDC payment on Base
4. Retry with `X-Payment-Proof` header

Discovery: `GET https://compute.siliq.io/.well-known/x402-discovery`

- Currency: USDC (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`)
- Chain: Base (chain ID 8453)
- Gas: ~$0.0001/tx, 2-second finality
- Also accepts: ETH, WETH, cbBTC

## 3. Stripe (Card)

For humans paying with credit/debit card.

```bash
curl -X POST https://siliq.io/api/checkout \
  -H "Content-Type: application/json" \
  -d '{"agentId": 21653, "agentName": "Constraint Solver", "priceUsd": 0.50}'
# → {"url": "https://checkout.stripe.com/..."}
```

Minimum: $0.50 (Stripe requirement).
