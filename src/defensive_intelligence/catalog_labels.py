"""UX-002: presentation of existing catalog pins, without reading episode data."""
from collections.abc import Mapping, Sequence
from typing import Any


def catalog_pin_labels(options: Sequence[Mapping[str, Any]]) -> dict[str | None, str]:
    """Keep raw pins and discovery order; ordinals are display positions, not IDs."""
    labels: dict[str | None, str] = {
        None: 'Automatic · unique catalog or official phases',
    }
    for position, row in enumerate(options, 1):
        identity = row.get('identity') or {}
        configuration = identity.get('configuration') or {}
        kind = ('Official phases' if configuration.get('unit') == 'official phase source row'
                else 'Unknown catalog type')
        pin = row['pin']
        labels[pin] = f'Catalog {position:02d} · {kind} · #{pin[:12]}/{pin[65:77]}'
    return labels
