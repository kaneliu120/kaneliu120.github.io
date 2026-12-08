---
metaLinks:
  canonical: https://kaneliu120.github.io/x402-weekly/2026-w50-paris-hotels/
---

# One Paris weekend, 12 days apart: hotel prices from a pay-per-row API

*x402 weekly, week 50 of 2026. Each week I take one small dataset from my own pay-per-row endpoints and show how you would get it yourself.*

On 26 November I published a free sample from my Booking.com endpoint: hotels in Paris for two nights, 15 to 17 January 2027, two adults. On 8 December I ran the same search again to see how prices for exactly the same stay had moved.

The endpoint is paid per delivered row with [x402](https://x402.org), the HTTP 402 payment standard: no account, no API key. Below you can read the real price quote for free and see the payment code. The data in this post was collected by us directly from our own service, so the post has no payment of its own to show.

## What you need

- Python 3.10 or newer
- The example repo: [kaneliu120/opendata-x402-examples](https://github.com/kaneliu120/opendata-x402-examples)
- To pay (step 2 only): a wallet with a little USDC on Base

```bash
git clone https://github.com/kaneliu120/opendata-x402-examples
cd opendata-x402-examples/python
```

## Step 1: read the price for free

Every endpoint answers an unpaid request with HTTP 402 and a quote. `quote.py` sends that unpaid request and prints the quote. It uses only the Python standard library, signs nothing and spends nothing.

```bash
python3 quote.py booking-com search \
  '{"destination": "Paris", "checkin": "2027-01-15", "checkout": "2027-01-17", "adults": 2, "rooms": 1, "currency": "USD", "maxResults": 5}'
```

Real output on 8 December 2026:

```text
scheme  network       max charge (USDC)
upto    Base                   0.025000
exact   Base                   0.025000
upto    Polygon                0.025000
exact   Polygon                0.025000
upto    Arbitrum               0.025000
exact   Arbitrum               0.025000
upto    Monad                  0.025000
exact   Monad                  0.025000
upto    World Chain            0.025000
exact   World Chain            0.025000
exact   Solana                 0.025000
```

The quote is a ceiling: 5 rows at $0.005. With the `upto` scheme you sign for at most that amount and pay only for rows actually delivered. A call that returns no rows or fails is not charged.

## Step 2: pay and fetch (example code)

`fetch_paid.py` is example code built on the official [x402 Python SDK](https://pypi.org/project/x402/). It prefers `upto` on Base and refuses to sign any single payment above `--max-usd`. I have not run it end-to-end against a live payment, so read it before you use it and keep the cap small.

```python
client = x402Client().set_spend_controls({"max_amount_per_payment": f"${max_usd}"})
signer = EthAccountSigner(Account.from_key(private_key))
register_upto_evm_client(client, signer)
register_exact_evm_client(client, signer)
client.register_policy(prefer_network("eip155:8453"))
client.register_policy(prefer_scheme("upto"))

async with x402HttpxClient(client, timeout=90) as http:
    resp = await http.post(url, json=body)
```

```bash
pip install -r requirements.txt
export EVM_PRIVATE_KEY=0x...   # keep it out of shell history and git
python3 fetch_paid.py booking-com search \
  '{"destination": "Paris", "checkin": "2027-01-15", "checkout": "2027-01-17", "adults": 2, "rooms": 1, "currency": "USD", "sort": "popularity", "maxResults": 5}' \
  --max-usd 0.05 --out paris.json
```

## Step 3: compare with the 26 November sample

The 8 December data came from this request, collected at 04:44 UTC:

```json
{"destination": "Paris", "checkin": "2027-01-15", "checkout": "2027-01-17", "adults": 2, "children": 0, "rooms": 1,
 "currency": "USD", "lang": "en-us", "sort": "popularity", "enrichDetails": false, "maxResults": 5}
```

Both files are in the repo under `weekly/2026-w50-paris-hotels/data/`. `compare.py` matches hotels across the two pulls and prints the change in the two-night total:

```bash
python3 compare.py ../weekly/2026-w50-paris-hotels/data/2026-11-26-sample.csv \
                   ../weekly/2026-w50-paris-hotels/data/2026-12-08-top5.json
```

```text
hotel                                               before       now   change
Appartement coeur paris 16 victor hugo - 4P              -       351        -
Faubourg saint denis Charmant appartement 4P             -       354        -
Hotel Mercure La Sorbonne Saint-Germain-des-Prés       941       891    -5.4%
Ibis Styles Paris Batignolles                          305       311    +1.8%
Studio 15m - 3P - Gare de l'Est                          -       349        -
WIT Hotel                                              306         -        -

prices are whole-stay totals in USD
```

Same stay, two-night totals in USD:

| Hotel | Guest rating (8 Dec) | 26 Nov | 8 Dec | Change |
|---|---|---|---|---|
| Hotel Mercure La Sorbonne Saint-Germain-des-Prés | 8.8 (370 reviews) | 941.26 | 890.65 | -5.4% |
| Ibis Styles Paris Batignolles | 8.3 (3,220 reviews) | 304.90 | 310.50 | +1.8% |
| WIT Hotel | 7.7 on 26 Nov | 306.23 | not collected | - |

Two of the three sample hotels came back in this week's top five. The 4-star Mercure near the Sorbonne fell about 5%, from $941 to $891 for the two nights. The 3-star Ibis Styles in Batignolles rose about 2%, from $305 to $311. WIT Hotel was not in this week's top five, so I have no price for it this week. Two data points are not a trend; they only show how much a single stay can move in 12 days.

Here is this week's full top five in Booking.com's popularity order. The three that were not in the sample are apartments rather than hotels, all priced between $349 and $354 for the two nights:

| Listing | Type | Guest rating | Two-night total (USD) |
|---|---|---|---|
| Studio 15m - 3P - Gare de l'Est | Apartment | 7.1 (16 reviews) | 349.39 |
| Ibis Styles Paris Batignolles | Hotel | 8.3 (3,220 reviews) | 310.50 |
| Appartement coeur paris 16 victor hugo - 4P | Apartment | no reviews yet | 351.07 |
| Faubourg saint denis Charmant appartement 4P | Apartment | no reviews yet | 353.84 |
| Hotel Mercure La Sorbonne Saint-Germain-des-Prés | Hotel | 8.8 (370 reviews) | 890.65 |



## What a reader's run would cost

At $0.005 per row, the five-row search above costs at most $0.025, and less if fewer rows come back. The free quote in step 1 costs nothing.

## Notes

- Prices are for the dates and guests requested. They are a snapshot of public search results, not a booking guarantee.
- Fields can be empty when Booking.com does not show them. A missing price is not zero.
- The published data files keep only prices and public listing details.
- The example commands add `?src=kaneliu120-blog` to the URL. It only tells us which tutorial a call came from. Change or remove it with `--src`.
- The same data is available as a CSV order on [OpenData Shop](https://shop.opendata.best/products/booking-hotels-list) and over MCP at `https://x402.opendata.best/mcp`. Field descriptions: [Booking.com dataset page](https://kaneliu120.github.io/datasets/booking-com/).

Next week: the Python crawler repositories that gained the most GitHub stars this week.
