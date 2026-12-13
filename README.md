# Train delay predictor

Estimate a train's delay in minutes from its departure hour, day of the week, route distance and the previous train's delay. A React form sends these four values to a FastAPI endpoint backed by a scikit-learn random forest.

**Data limitation** — The default training run generates 5,000 synthetic journeys. This demonstrates how the model and API work together. It does not establish accuracy on real trains.

[Try the browser demo](https://train-umber-ten.vercel.app). Keep the default Monday 08:00 departure and 200 km route. Enter 10 minutes for the previous train's delay to get a 10.2 minute estimate from the small browser model.

## Two separate evaluations

[The station study](docs/station-study.md) compares adjacent station averages in 42 historical Indian train files. It uses 1,437 stop pairs and includes source attribution, code and a worked check. The data lacks individual-trip features, so those results are separate from the synthetic benchmark below.

[The synthetic benchmark](benchmark.py) uses a fixed seed of 42 and the same 4,000 training and 1,000 holdout rows for all three methods. Run `python benchmark.py` to repeat it. Reference results used scikit-learn 1.8.0. The pinned API dependencies can produce slightly different scores.

| Method | Mean absolute error on simulated trips | R² |
| --- | ---: | ---: |
| Training-set median | 3.189 min | — |
| Browser preview, 8 trees | 2.362 min | 0.4567 |
| Python API, 200 trees | 2.307 min | 0.4636 |

## Run the API

Both the Python service and the Vite app live at the repository root. From that directory, create a virtual environment with Python 3.11 or 3.12.

```sh
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` in a POSIX shell. Then run the following commands.

```sh
python -m pip install -r requirements.txt
python train_model.py
python -m uvicorn main:app --reload
```

[Check model status](http://localhost:8000/health). The field `model_loaded` should be `true`. If it is false, check that training created `model/train_delay_model.pkl` and restart the API from the same directory.

## Try a prediction

Open [the API explorer](http://localhost:8000/docs) and use `POST /predict-delay` with this example.

```json
{
  "scheduled_hour": 8,
  "day_of_week": 0,
  "distance_km": 200,
  "previous_delay_min": 10
}
```

Monday at 08:00 falls in the morning peak. Expect a nonnegative `predicted_delay_min` and `is_peak_hour` set to `true`. Changing the hour to `24` should return HTTP 422. The `confidence_note` field discloses that uncertainty is uncalibrated.

## Run the interface

In a second terminal at the same repository root, run `npm ci` and `npm run dev`. Open the URL Vite prints. The [development proxy](vite.config.js) sends requests to port 8000. Set `VITE_API_URL` only when targeting a different API server.

## Model and data

[The training script](train_model.py) adds peak-hour and weekend indicators, holds out 20% of the rows and fits 200 trees with maximum depth 12. It reports mean absolute error in minutes and R² on the holdout.

To use your own data, run `python train_model.py --data journeys.csv`. Supply the four fields from the example plus `actual_delay_min`. Hours run from 0 to 23 and weekdays from 0 (Monday) to 6 (Sunday).

[Form](src/components/PredictorForm.jsx) · [API and validation](main.py) · [Training](train_model.py) · [Results](src/components/ResultCard.jsx)

## Browser demo and tests

When a browser requests the API root, FastAPI serves a [standalone form](demo.html). It includes the same preview code and eight trees as the React app, so the inputs stay in the browser. Requests using `Accept: application/json` or `*/*` still get the service status as JSON. The prediction endpoint remains separate.

A static production build without an API URL uses the [small exported forest](src/preview-model.json) directly in the browser. The development server uses FastAPI. When a configured API is unreachable the interface labels the fallback. Regenerate the preview only with `python benchmark.py --export-preview` and check both reference predictions before committing the model.

Run `python -m pip install httpx==0.27.2` after the Python requirements, then `python -m unittest discover -s tests -v` and `npm test` with Node.js 24. [GitHub Actions](https://github.com/Srimanihandan/train/actions/workflows/verify.yml) tests the API, builds the UI and checks the same prediction in both versions of the form using headless Chrome.
