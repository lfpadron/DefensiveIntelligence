"""Pure optional filters, stable sorting and bounded pagination."""
QUICK_FILTERS = {
    'Defensive transitions': ('defending_transition',),
    'Defending quick breaks': ('defending_quick_break',),
    'Transitions & quick breaks': ('defending_transition', 'defending_quick_break'),
    'Defensive blocks': ('high_block', 'medium_block', 'low_block'),
    'High block': ('high_block',), 'Medium block': ('medium_block',), 'Low block': ('low_block',),
    'All tactical phases': (),
}
SORTS = {'Chronology': 'start_seconds', 'Duration': 'duration_seconds', 'XY coverage': 'xy_coverage',
         'Detection coverage': 'detection_coverage', 'Pose coverage': 'pose_coverage', 'Phase ID': 'phase_id'}


def default_filters():
    return dict(quick='Defensive transitions', categories={}, ranges={}, availability={},
                sort='Chronology', descending=False)


def quick_counts(rows):
    return {name: sum(not categories or r['defensive_phase'] in categories for r in rows)
            for name, categories in QUICK_FILTERS.items()}


def apply_filters(rows, configuration):
    quick = QUICK_FILTERS[configuration.get('quick', 'Defensive transitions')]
    result = []
    for row in rows:
        if quick and row['defensive_phase'] not in quick: continue
        if any(options and row.get(field) not in options for field, options in configuration.get('categories', {}).items()): continue
        keep = True
        for field, rule in configuration.get('ranges', {}).items():
            if not rule.get('enabled'): continue
            value = row.get(field)
            if value is None:
                keep &= rule.get('include_unknown', True)
            else:
                keep &= (rule.get('min') is None or value >= rule['min']) and (rule.get('max') is None or value <= rule['max'])
        for field, choice in configuration.get('availability', {}).items():
            if choice != 'Any':
                expected = {'Available': True, 'Unavailable': False, 'Unknown': None}[choice]
                keep &= row.get(field) is expected
        if keep: result.append(row)
    return result


def sort_episodes(rows, name='Chronology', descending=False):
    field = SORTS[name]
    # Unknown values always last, including descending; period precedes clock.
    known = [r for r in rows if r.get(field) is not None]
    unknown = [r for r in rows if r.get(field) is None]
    def key(row):
        value = (row.get('period') or 99, row[field]) if name == 'Chronology' else (row[field],)
        return (*value, row['source_row'])
    return sorted(known, key=key, reverse=descending)+sorted(unknown, key=lambda r: r['source_row'])


def filtered_catalog(rows, config):
    return sort_episodes(apply_filters(rows, config), config.get('sort', 'Chronology'), config.get('descending', False))


def page_rows(rows, page=0, size=25):
    if size not in (10, 25, 50): raise ValueError('Unsupported page size')
    page = max(0, min(page, max(0, (len(rows)-1)//size)))
    return rows[page*size:(page+1)*size], page


def neighbor(rows, episode_id, delta):
    ids = [r['episode_id'] for r in rows]
    if episode_id not in ids: return None
    position = ids.index(episode_id)+delta
    return rows[position] if 0 <= position < len(rows) else None
