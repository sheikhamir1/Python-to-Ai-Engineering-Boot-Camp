from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Sequence
@dataclass
class ServiceMap:
    services: list[dict] = field(default_factory=list)
def map_services(files: Sequence[tuple[str, str]]) -> ServiceMap:
    service_files: dict[str, list[str]] = defaultdict(list)
    seen_paths: dict[str, set[str]] = defaultdict(set)
    for file_path, content in files:
        lowered = file_path.lower()
        if "service" in lowered or "services/" in lowered:
            category = "services"
        elif "model" in lowered or "models/" in lowered:
            category = "models"
        elif "route" in lowered or "routes/" in lowered or "controller" in lowered:
            category = "routes"
        elif "middleware" in lowered:
            category = "middleware"
        elif "repository" in lowered or "repositories/" in lowered:
            category = "repositories"
        else:
            category = "other"
        if file_path not in seen_paths[category]:
            seen_paths[category].add(file_path)
            service_files[category].append(file_path)
    services = []
    for name, paths in sorted(service_files.items()):
        if paths:
            services.append(
                {
                    "name": name,
                    "file_count": len(paths),
                    "files": paths,
                }
            )
    return ServiceMap(services=services)