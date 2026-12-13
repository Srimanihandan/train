import { test } from 'node:test';
import assert from 'node:assert/strict';
import { previewPrediction } from '../src/preview.mjs';
import model from '../src/preview-model.json' with { type: 'json' };

const sample = { scheduled_hour: 8, day_of_week: 0, distance_km: 200, previous_delay_min: 10 };

test('the exported forest matches two Python reference predictions to one decimal', () => {
  assert.equal(previewPrediction(sample, model).predicted_delay_min, 10.2);
  const other = { scheduled_hour: 12, day_of_week: 6, distance_km: 60, previous_delay_min: 0 };
  assert.equal(previewPrediction(other, model).predicted_delay_min, 1.8);
});
test('the preview marks both rush periods and identifies its source', () => {
  for (let hour = 0; hour < 24; hour++) {
    const result = previewPrediction({ ...sample, scheduled_hour: hour }, model);
    assert.equal(result.is_peak_hour, [7, 8, 9, 17, 18, 19].includes(hour));
    assert.equal(result.preview, true);
  }
});
test('invalid distance, weekday, hour and delay inputs are rejected', () => {
  for (const bad of [{ distance_km: 0 }, { day_of_week: 7 }, { scheduled_hour: 24 }, { previous_delay_min: NaN }]) {
    assert.throws(() => previewPrediction({ ...sample, ...bad }, model), RangeError);
  }
});
