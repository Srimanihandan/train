import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
import main
from train_model import FEATURE_COLS, generate_synthetic_data, train
from station_study import compare

SAMPLE = dict(scheduled_hour=8, day_of_week=0, distance_km=200, previous_delay_min=10)


class PredictionTests(unittest.TestCase):
    def test_landing_page_keeps_the_json_contract(self):
        with TestClient(main.app) as client:
            self.assertEqual(client.get('/').json(), {'message': 'Train Delay Predictor API is running.'})
            page = client.get('/', headers={'Accept': 'text/html,application/xhtml+xml'})
            self.assertEqual(page.status_code, 200)
            self.assertEqual(page.headers['vary'], 'Accept')
            self.assertIn('id="previous_delay_min"', page.text)
            self.assertIn('function previewPrediction(', page.text)
            self.assertNotIn('/* PREVIEW_', page.text)

    def test_peak_hour_boundaries(self):
        expected = {7, 8, 9, 17, 18, 19}
        self.assertEqual({h for h in range(24) if main.is_peak_hour(h)}, expected)

    def test_features_match_training_columns(self):
        data = main.engineer_features(main.DelayRequest(**SAMPLE))
        self.assertEqual(data.columns.tolist(), FEATURE_COLS)
        self.assertEqual(data.iloc[0].tolist(), [10, 200, 8, 0, 1, 0])

    def test_weekend_start(self):
        flags = [int(main.engineer_features(main.DelayRequest(**{**SAMPLE, 'day_of_week': d}))
                     .iloc[0]['is_weekend']) for d in [4, 5, 6]]
        self.assertEqual(flags, [0, 1, 1])

    def test_require_model(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(main, 'MODEL_PATH', str(Path(folder) / 'missing.pkl')):
            with TestClient(main.app) as client:
                self.assertFalse(client.get('/health').json()['model_loaded'])
                self.assertEqual(client.post('/predict-delay', json=SAMPLE).status_code, 503)

    def test_request_bounds(self):
        with TestClient(main.app) as client:
            for field, value in [('scheduled_hour', 24), ('day_of_week', -1),
                                 ('distance_km', 0), ('previous_delay_min', -2)]:
                with self.subTest(field=field):
                    response = client.post('/predict-delay', json={**SAMPLE, field: value})
                    self.assertEqual(response.status_code, 422)

    def test_fit_save_load_and_predict(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / 'test.pkl')
            with patch('train_model.MODEL_DIR', folder), patch('train_model.MODEL_PATH', path):
                train(generate_synthetic_data(400))
            with patch.object(main, 'MODEL_PATH', path), patch.object(main, 'model', None):
                with TestClient(main.app) as client:
                    self.assertTrue(client.get('/health').json()['model_loaded'])
                    response = client.post('/predict-delay', json=SAMPLE)
                    self.assertEqual(response.status_code, 200)
                    data = response.json()
                    self.assertTrue(data['is_peak_hour'])
                    self.assertGreaterEqual(data['predicted_delay_min'], 0)
                    self.assertNotIn('High confidence', data['confidence_note'])

    def test_station_comparison_excludes_the_evaluated_service(self):
        result = compare({'A': [0, 5], 'B': [50, 55]})
        self.assertEqual(result['paired stops'], 2)
        self.assertEqual(result['other trains median MAE'], 50)
        self.assertEqual(result['previous station MAE'], 5)


if __name__ == '__main__':
    unittest.main()
