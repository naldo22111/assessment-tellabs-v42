import csv
import io
import re
from dataclasses import dataclass
from typing import Dict
from typing import Iterable
from typing import List
from typing import Optional


@dataclass
class W13Record:
    ran_node: Optional[str]
    station_id: Optional[str]
    municipio: Optional[str]
    uf: Optional[str]
    bsc_rnc: Optional[str]


@dataclass
class W13CorrelationResult:
    ran_node: Optional[str]
    station_id: Optional[str]
    municipio: Optional[str]
    uf: Optional[str]
    bsc_rnc: Optional[str]
    rnc_effective: Optional[str]
    source: Optional[str]


def correlate_w13(
    w13_text: str,
    ran_node: Optional[str] = None,
    station_id: Optional[str] = None,
    interface_description: Optional[str] = None,
) -> W13CorrelationResult:
    """Correlate W13 data by RAN Node and Station ID.

    Precedence rule for RNC effective:
    1) W13 bsc_rnc
    2) RNC parsed from interface description
    """
    records = parse_w13(w13_text)
    index = build_w13_index(records)

    resolved_ran_node = ran_node or _extract_ran_node(interface_description or "")
    resolved_station_id = station_id or _extract_station_id(interface_description or "")

    matched = _find_w13_record(index, resolved_ran_node, resolved_station_id)
    rnc_from_ifdesc = _extract_rnc(interface_description or "")

    if matched:
        rnc_effective = matched.bsc_rnc or rnc_from_ifdesc
        source = "w13" if matched.bsc_rnc else ("interface_description" if rnc_from_ifdesc else None)
        return W13CorrelationResult(
            ran_node=matched.ran_node or resolved_ran_node,
            station_id=matched.station_id or resolved_station_id,
            municipio=matched.municipio,
            uf=matched.uf,
            bsc_rnc=matched.bsc_rnc,
            rnc_effective=rnc_effective,
            source=source,
        )

    return W13CorrelationResult(
        ran_node=resolved_ran_node,
        station_id=resolved_station_id,
        municipio=None,
        uf=None,
        bsc_rnc=None,
        rnc_effective=rnc_from_ifdesc,
        source="interface_description" if rnc_from_ifdesc else None,
    )


def parse_w13(w13_text: str) -> List[W13Record]:
    """Parse W13 file content.

    Supported formats:
    - CSV with comma, semicolon, tab or pipe delimiters
    - Header aliases in Portuguese/English for requested fields
    """
    lines = [line for line in w13_text.splitlines() if line.strip()]
    if not lines:
        return []

    delimiter = _detect_delimiter(lines)
    reader = csv.DictReader(io.StringIO("\n".join(lines)), delimiter=delimiter)

    records: List[W13Record] = []
    for row in reader:
        normalized = {_normalize_header(k): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}

        record = W13Record(
            ran_node=_first_non_empty(
                normalized,
                [
                    "ran_node",
                    "rannode",
                    "ran",
                    "node",
                    "site",
                    "nome_do_site",
                ],
            ),
            station_id=_first_non_empty(
                normalized,
                [
                    "station_id",
                    "stationid",
                    "id_estacao",
                    "idestacao",
                    "estacao",
                    "site_id",
                ],
            ),
            municipio=_first_non_empty(
                normalized,
                ["municipio", "cidade", "city"],
            ),
            uf=_first_non_empty(normalized, ["uf", "estado", "state"]),
            bsc_rnc=_first_non_empty(
                normalized,
                [
                    "bsc_rnc",
                    "bscrnc",
                    "bsc",
                    "rnc",
                    "bsc_ou_rnc",
                    "controlador",
                ],
            ),
        )

        if not any([record.ran_node, record.station_id, record.municipio, record.uf, record.bsc_rnc]):
            continue

        records.append(record)

    return records


def build_w13_index(records: Iterable[W13Record]) -> Dict[str, Dict[str, W13Record]]:
    """Create index maps by RAN Node and by Station ID."""
    by_ran_node: Dict[str, W13Record] = {}
    by_station_id: Dict[str, W13Record] = {}

    for record in records:
        if record.ran_node:
            by_ran_node[_key(record.ran_node)] = record
        if record.station_id:
            by_station_id[_key(record.station_id)] = record

    return {
        "by_ran_node": by_ran_node,
        "by_station_id": by_station_id,
    }


def _find_w13_record(
    index: Dict[str, Dict[str, W13Record]],
    ran_node: Optional[str],
    station_id: Optional[str],
) -> Optional[W13Record]:
    if ran_node:
        record = index["by_ran_node"].get(_key(ran_node))
        if record:
            return record

    if station_id:
        record = index["by_station_id"].get(_key(station_id))
        if record:
            return record

    return None


def _extract_ran_node(text: str) -> Optional[str]:
    # Common markers: RAN Node: XXX, RAN_NODE=XXX, RAN-XXX
    patterns = [
        r"\bran[_\s-]*node\s*[:=]\s*([A-Za-z0-9_.-]+)",
        r"\bran\s*[:=]\s*([A-Za-z0-9_.-]+)",
    ]
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def _extract_station_id(text: str) -> Optional[str]:
    patterns = [
        r"\bstation[_\s-]*id\s*[:=]\s*([A-Za-z0-9_.-]+)",
        r"\bid[_\s-]*estacao\s*[:=]\s*([A-Za-z0-9_.-]+)",
    ]
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def _extract_rnc(text: str) -> Optional[str]:
    patterns = [
        r"\brnc\s*[:=\-]\s*([A-Za-z0-9_.-]+)",
        r"\bbsc/rnc\s*[:=]\s*([A-Za-z0-9_.-]+)",
        r"\bbsc\s*[:=\-]\s*([A-Za-z0-9_.-]+)",
    ]
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            value = m.group(1).strip()
            if value:
                return value
    return None


def _detect_delimiter(lines: List[str]) -> str:
    candidates = [";", ",", "\t", "|"]
    header = lines[0]
    counts = {delimiter: header.count(delimiter) for delimiter in candidates}
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else ";"


def _normalize_header(value: str) -> str:
    value = value.strip().lower()
    value = value.replace("/", "_")
    value = value.replace("-", "_")
    value = value.replace(" ", "_")
    value = re.sub(r"_+", "_", value)
    return value


def _first_non_empty(row: Dict[str, str], keys: List[str]) -> Optional[str]:
    for key in keys:
        value = row.get(key)
        if value:
            return value
    return None


def _key(value: str) -> str:
    return value.strip().upper()
