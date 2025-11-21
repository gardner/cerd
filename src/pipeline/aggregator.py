import json
import logging
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class Aggregator:
    def __init__(self, input_dir: Path, output_dir: Path):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.data: List[Dict] = []

        # Aggregated structures
        self.themes: Dict[str, Any] = {}
        self.groups: Dict[str, Any] = {}
        self.harms: Dict[str, Any] = {}
        self.countries: Dict[str, Any] = {}
        self.laws_events: List[Dict] = []
        self.overview: Dict[str, Any] = {}

    def load_data(self):
        """Load all analysis JSON files."""
        logger.info("Loading analysis data...")
        for country_dir in self.input_dir.iterdir():
            if not country_dir.is_dir() or country_dir.name.startswith("."):
                continue

            for file_path in country_dir.glob("*.json"):
                try:
                    item = json.loads(file_path.read_text(encoding="utf-8"))
                    self.data.append(item)
                except Exception as e:
                    logger.error(f"Failed to load {file_path}: {e}")
        logger.info(f"Loaded {len(self.data)} documents.")

    def process(self):
        """Process loaded data to build aggregations."""
        if not self.data:
            logger.warning("No data to process.")
            return

        # Counters
        theme_counts = Counter()
        group_counts = Counter()
        harm_counts = Counter()
        country_counts = Counter()

        # Mappings for details
        theme_details = defaultdict(lambda: {"count": 0, "countries": set(), "quotes": []})
        group_details = defaultdict(lambda: {"count": 0, "countries": set(), "themes": Counter()})
        country_details = defaultdict(lambda: {"count": 0, "themes": Counter(), "groups": Counter(), "harms": Counter(), "laws": []})

        for item in self.data:
            country = item.get("country")
            analysis = item.get("analysis", {})

            country_counts[country] += 1
            country_details[country]["count"] += 1

            # Process Themes
            for theme in analysis.get("themes", []):
                name = theme["name"]
                theme_counts[name] += 1
                theme_details[name]["count"] += 1
                theme_details[name]["countries"].add(country)
                theme_details[name]["description"] = theme.get("description", "") # Last one wins for now
                country_details[country]["themes"][name] += 1

            # Process Groups
            for group in analysis.get("affected_groups", []):
                name = group["name"]
                group_counts[name] += 1
                group_details[name]["count"] += 1
                group_details[name]["countries"].add(country)
                country_details[country]["groups"][name] += 1

                # Co-occurrence with themes
                for theme in analysis.get("themes", []):
                    group_details[name]["themes"][theme["name"]] += 1

            # Process Harms
            for harm in analysis.get("harms", []):
                name = harm["name"]
                harm_counts[name] += 1
                country_details[country]["harms"][name] += 1

            # Process Laws/Events
            for law in analysis.get("laws_and_events", []):
                law["country"] = country
                self.laws_events.append(law)
                country_details[country]["laws"].append(law)

        # Finalize Themes
        self.themes = []
        for name, details in theme_details.items():
            self.themes.append({
                "name": name,
                "count": details["count"],
                "country_count": len(details["countries"]),
                "description": details.get("description", "")
            })
        self.themes.sort(key=lambda x: x["count"], reverse=True)

        # Finalize Groups
        self.groups = []
        for name, details in group_details.items():
            self.groups.append({
                "name": name,
                "count": details["count"],
                "country_count": len(details["countries"]),
                "top_themes": [t[0] for t in details["themes"].most_common(5)]
            })
        self.groups.sort(key=lambda x: x["count"], reverse=True)

        # Finalize Harms
        self.harms = [{"name": name, "count": count} for name, count in harm_counts.most_common()]

        # Finalize Countries
        for country, details in country_details.items():
            self.countries[country] = {
                "name": country,
                "submission_count": details["count"],
                "top_themes": [t for t, c in details["themes"].most_common(10)],
                "top_groups": [g for g, c in details["groups"].most_common(10)],
                "top_harms": [h for h, c in details["harms"].most_common(10)],
                "laws_events": details["laws"]
            }

        # Overview
        self.overview = {
            "total_submissions": len(self.data),
            "total_countries": len(country_counts),
            "top_themes": self.themes[:5],
            "top_groups": self.groups[:5],
            "top_harms": self.harms[:5]
        }

    def save(self):
        """Write all JSON files."""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Save main collections
        (self.output_dir / "overview.json").write_text(json.dumps(self.overview, indent=2), encoding="utf-8")
        (self.output_dir / "themes.json").write_text(json.dumps(self.themes, indent=2), encoding="utf-8")
        (self.output_dir / "groups.json").write_text(json.dumps(self.groups, indent=2), encoding="utf-8")
        (self.output_dir / "harms.json").write_text(json.dumps(self.harms, indent=2), encoding="utf-8")
        (self.output_dir / "laws_events.json").write_text(json.dumps(self.laws_events, indent=2), encoding="utf-8")

        # Save countries
        countries_dir = self.output_dir / "countries"
        countries_dir.mkdir(exist_ok=True)

        # Index
        country_index = [{"name": c, "count": d["submission_count"]} for c, d in self.countries.items()]
        country_index.sort(key=lambda x: x["name"])
        (countries_dir / "index.json").write_text(json.dumps(country_index, indent=2), encoding="utf-8")

        # Individual country files
        for country, data in self.countries.items():
            (countries_dir / f"{country}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

        logger.info(f"Saved aggregated data to {self.output_dir}")
