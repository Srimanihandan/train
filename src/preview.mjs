// Follow the same feature order and split rules as the exported scikit-learn trees.
export function previewPrediction(form, model) {
  const { scheduled_hour: hour, day_of_week: day, distance_km: distance, previous_delay_min: prior } = form;
  if (!Number.isInteger(hour) || hour < 0 || hour > 23 ||
      !Number.isInteger(day) || day < 0 || day > 6 ||
      !Number.isFinite(distance) || distance <= 0 || !Number.isFinite(prior) || prior < 0) {
    throw new RangeError('Check the hour, day, distance and previous delay.');
  }
  const peak = (hour >= 7 && hour <= 9) || (hour >= 17 && hour <= 19);
  const row = { ...form, is_peak_hour: Number(peak), is_weekend: Number(day >= 5) };
  const features = model.features.map(key => Math.fround(row[key]));
  const predictions = model.trees.map(nodes => {
    let node = nodes[0];
    while (Array.isArray(node)) {
      const [feature, threshold, left, right] = node;
      node = nodes[features[feature] <= threshold ? left : right];
    }
    return node;
  });
  const mean = predictions.reduce((a, b) => a + b, 0) / predictions.length;
  return {
    predicted_delay_min: Number(mean.toFixed(1)),
    is_peak_hour: peak,
    confidence_note: 'Browser demo · 8 trees',
    preview: true
  };
}
