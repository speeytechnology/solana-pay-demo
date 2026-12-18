# speey-solana-pay-demo

Minimal **demo merchant** for **Speey Technology**: talks to [speey-solana-payment-gateway](https://github.com/Speey-Technology/speey-solana-payment-gateway) to create intents and confirm payments.

## Prerequisites

Run the gateway on port `8090` (devnet):

```bash
# terminal 1
cd ../speey-solana-payment-gateway
source .venv/bin/activate
export SOLANA_RPC_URL=https://api.devnet.solana.com
uvicorn app.main:app --port 8090
```

## Run demo

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DEMO_RECIPIENT=<your_devnet_pubkey>
export GATEWAY_URL=http://127.0.0.1:8090
uvicorn app.main:app --reload --port 8091
```

## Try it

```bash
curl -s -X POST http://127.0.0.1:8091/checkout | jq .

# After paying with Phantom (devnet), confirm:
curl -s -X POST "http://127.0.0.1:8091/confirm/<intent_id>" \
  -H 'Content-Type: application/json' \
  -d '{"signature":"<TX_SIG>"}' | jq .
```

## License

MIT © Speey Technology