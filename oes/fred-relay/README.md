# OES FRED relay

A tiny Cloudflare Worker that lets the Data Cleaning Lab's **FRED** tab load any FRED series straight into the browser, with no download.

FRED does not answer requests that come straight from a web page, and FRED's terms forbid keeping copies of its data. So the Lab asks this relay, the relay asks the FRED API with your key, and the answer goes back to the page. Nothing is stored or cached. Until the relay is set up, the FRED tab keeps working with its download route.

## What you need (both free)

- A **FRED API key**, in your name.
- A **Cloudflare account**, in your name (the same one as the AI Studio worker is fine).

## Setup in the Cloudflare dashboard (no command line)

1. **FRED key:** sign in at https://fredaccount.stlouisfed.org, open **API Keys**, choose **Request API Key**, describe the use (for example "OES Data Cleaning Lab, research data tool"), and copy the 32-character key.
2. **Create the Worker:** sign in at https://dash.cloudflare.com, open **Workers & Pages**, choose **Create**, then **Create Worker** (Hello World). Name it `oes-fred-relay` and press **Deploy**.
3. **Paste the code:** on the Worker's page choose **Edit code**, delete what is there, paste the whole of [`src/index.js`](src/index.js), and press **Deploy**.
4. **Add the key:** open the Worker's **Settings → Variables and Secrets**, choose **Add**, pick type **Secret**, name it `FRED_API_KEY`, paste the key, and save. (Optional: add a plain variable `ALLOWED_ORIGINS` = `https://tuhingm.github.io`; that is already the default.)
5. **Check it:** open `https://oes-fred-relay.<your-subdomain>.workers.dev/health` in a browser. It should show `"ok":true,"key":true`.
6. **Connect the Lab:** put the Worker address (without `/health`) in [`../data/fred-relay.json`](../data/fred-relay.json) as `"url"`, for example `"url": "https://oes-fred-relay.<your-subdomain>.workers.dev"`, and commit. The address is not secret; the key stays in Cloudflare.

## Setup with Wrangler (command line, optional)

```bash
cd oes/fred-relay
npm install -g wrangler
wrangler login
wrangler secret put FRED_API_KEY   # paste the key when asked
wrangler deploy
```

## How it behaves

- `GET /series?ids=GDPC1,UNRATE&start=1990&end=2026`: up to 20 series per request, with title, units, frequency and a `copyright` flag (FRED marks copyrighted series in their notes; FRED allows personal and educational use of those, and other uses need the owner's permission).
- `GET /search?q=korea+exchange+rate`: the 30 most popular matching series.
- `GET /health`: whether the key is set.
- Answers only the OES website (`ALLOWED_ORIGINS`) and refuses other sites; every answer is sent with `Cache-Control: no-store`.
- The Lab shows FRED's required notice: "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis", with a link to the FRED API terms of use.
- Cloudflare's free plan allows 100,000 requests a day; FRED allows about 120 requests a minute per key. Each series costs two FRED requests.
