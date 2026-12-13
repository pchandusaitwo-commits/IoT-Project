import csv
from pathlib import Path


class DatasetCollector:

    def __init__(self, filename="iot_dataset.csv"):

        self.filename = Path(filename)

        self.columns = [
            "packet_size",
            "packets_per_second",
            "bytes_per_second",
            "unique_destinations",
            "mean_packet_size",
            "protocol_code",
            "is_new_destination",
            "label"
        ]

        if not self.filename.exists():

            with open(self.filename, "w", newline="") as file:
                writer = csv.DictWriter(
                    file, fieldnames=self.columns
                )
                writer.writeheader()

    def save(self, features, label):

        row = {
            key: features[key]
            for key in self.columns
            if key != "label"
        }

        row["label"] = label

        with open(self.filename, "a", newline="") as file:

            writer = csv.DictWriter(
                file, fieldnames=self.columns
            )

            writer.writerow(row)