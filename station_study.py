"""Compare station-average baselines. The input contains no individual journey labels."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean, median


def read_routes(folder):
    routes = {}
    stations = set()
    for path in sorted(Path(folder).glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))
        if len(rows) < 2:
            raise ValueError(f"{path.name} needs at least two stops")
        delays = []
        for row in rows:
            delay = float(row["Average_Delay(min)"])
            if not math.isfinite(delay) or delay < 0:
                raise ValueError(f"Invalid delay in {path.name}")
            stations.add(row["Station"].strip())
            delays.append(delay)
        routes[path.stem] = delays
    return routes, len(stations)


def compare(routes):
    if len(routes) < 2:
        raise ValueError("Provide at least two train files")
    typical_errors, adjacent_errors = [], []
    wins = 0
    for train_id, stops in routes.items():
        other = [d for k, series in routes.items() if k != train_id for d in series]
        typical = median(other)
        baseline = [abs(d - typical) for d in stops[1:]]
        adjacent = [abs(a - b) for a, b in zip(stops, stops[1:])]
        wins += mean(adjacent) < mean(baseline)
        typical_errors.extend(baseline)
        adjacent_errors.extend(adjacent)
    return {
        "train files": len(routes),
        "station rows": sum(map(len, routes.values())),
        "paired stops": len(adjacent_errors),
        "other trains median MAE": round(mean(typical_errors), 2),
        "previous station MAE": round(mean(adjacent_errors), 2),
        "trains with lower previous-station error": wins,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("routes", type=Path, help="Path to the source Train_Route folder")
    data, stations = read_routes(parser.parse_args().routes)
    print(f"unique station codes: {stations}")
    for key, value in compare(data).items():
        print(f"{key}: {value}")
