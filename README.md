# Train delay predictor

Estimate a train's delay in minutes from its departure hour, day of the week, route distance and the previous train's delay. A React form sends these four values to a FastAPI endpoint backed by a scikit-learn random forest.

**Data limitation** — The default training run generates 5,000 synthetic journeys. This demonstrates how the model and API work together. It does not establish accuracy on real trains.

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

Monday at 08:00 falls in the morning peak. Expect a nonnegative `predicted_delay_min` and `is_peak_hour` set to `true`. Changing the hour to `24` should return HTTP 422. The `confidence_note` is a rule-based message, not a calibrated probability.

## Run the interface

In a second terminal at the same repository root, run `npm ci` and `npm run dev`. Open the URL Vite prints. The [development proxy](vite.config.js) sends requests to port 8000. Set `VITE_API_URL` only when targeting a different API server.

## Model and data

[The training script](train_model.py) adds peak-hour and weekend indicators, holds out 20% of the rows and fits 200 trees with maximum depth 12. It reports mean absolute error in minutes and R² on the holdout.

To use your own data, run `python train_model.py --data journeys.csv`. Supply the four fields from the example plus `actual_delay_min`. Hours run from 0 to 23 and weekdays from 0 (Monday) to 6 (Sunday).

[Form](src/components/PredictorForm.jsx) · [API and validation](main.py) · [Training](train_model.py) · [Results](src/components/ResultCard.jsx)
