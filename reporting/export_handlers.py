import csv
import json
import os


class CsvExporter:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export(self, filename, rows):
        if not rows:
            return
        path = os.path.join(self.output_dir, filename)
        fieldnames = list(rows[0].keys()) if isinstance(rows[0], dict) else None

        with open(path, "w", newline="") as f:
            if fieldnames:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            else:
                writer = csv.writer(f)
                writer.writerows(rows)
        return path


class JsonExporter:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export(self, filename, data):
        path = os.path.join(self.output_dir, filename)
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        return path
