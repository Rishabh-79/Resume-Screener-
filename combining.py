import json
from glob import glob

all_data = []

for file in glob("ResumesJsonAnnotated/*.json"):
    print("hi")
    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)
        all_data.append(data)

with open("merged_data.json", "w", encoding="utf-8") as out:
    json.dump(all_data, out, indent=2)

print("Merged Resume Data.json")
