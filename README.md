# FraudShield-AI

**Which payments deserve a second look?** Score payment scenarios and explore the cost of missed alerts.

Python 3.12 · Flask · Local interactive demo · JSON export

## Try it

Set the threshold to 0.35. The demo flags 3 of 5 payments. Raise it to 0.90 and inspect the holdout recall.

```sh
python -m venv .venv
# Windows PowerShell activation is .venv\Scripts\Activate.ps1
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
```

Open [the dashboard](http://127.0.0.1:8101/). Use Reset example to return to the demonstration data. No API key is required.

## How it works

```mermaid
flowchart TD
    A["Synthetic payments"] --> B["Flask input checks"]
    B --> C["Logistic regression"]
    C --> D["Review queue"]
    D --> E["Dashboard and JSON export"]
```

Each payment needs amount and usual spend in rupees, attempts in the last hour, new_device (0 or 1) and hour (0–23). The model learns from 4,500 simulated payments and scores another 1,500. The score is the fitted positive-class probability on synthetic data. The reason shows the largest positive standardized feature contribution in log odds.

## API

With the app running, send the supplied sample from a second terminal in the project folder.

```sh
curl -H "Content-Type: application/json" --data-binary @example.json http://127.0.0.1:8101/api/analyze
```

The response includes metrics, columns, rows and a note. Invalid fields return HTTP 400. The request limit is 5 MB. Use trusted examples locally. The service has no authentication.

## Container

```sh
docker build -t fraudshield-ai .
docker run --rm -p 127.0.0.1:8101:8101 fraudshield-ai
```

The GitHub Actions workflow runs unit tests and builds the container on push and pull requests. It does not publish an image.

## Scope and credits

Why does recall fall? A stricter cutoff excludes lower-scored positives as well as false alarms. The sample generator uses the same relationships as the model. Real performance is unknown.

[Interview notes](INTERVIEW.md) · [Example input](example.json) · [Related work](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook)

Original educational implementation developed with AI assistance. The linked project is background reading. The runtime dependencies are listed in requirements.txt. Example data is fictional.
