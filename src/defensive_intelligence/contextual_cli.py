"""Explicit F1.3 local analysis; optional download is limited to the event CSV."""
import argparse
import json
from .catalog import cache_root,load_catalog,write_json_atomic
from .download import download_asset
from .contextual_contracts import ContextConfig
from .contextual_pipeline import run_contextual,save_contextual


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--match',required=True)
    parser.add_argument('--download-events-confirmed',action='store_true')
    parser.add_argument('--bin-seconds',type=int,choices=[1,5,10],default=5)
    parser.add_argument('--tolerance-seconds',type=float,default=0)
    parser.add_argument('--event-anchor',choices=['start','end'],default='start')
    parser.add_argument('--coverage-thresholds',default='0.5,0.75,0.9,0.95,1.0')
    args=parser.parse_args();root=cache_root();_,manifest,tree,_=load_catalog(root)
    if args.download_events_confirmed:download_asset(args.match,'events',manifest,root,tree=tree)
    config=ContextConfig(bin_seconds=args.bin_seconds,tolerance_seconds=args.tolerance_seconds,event_anchor=args.event_anchor,
                          coverage_thresholds=tuple(float(x) for x in args.coverage_thresholds.split(',')))
    bundle=run_contextual(args.match,manifest,tree,root,config)
    folder=save_contextual(bundle,root)
    result={'output_directory':str(folder),'status':bundle['status'],'original_unchanged':bundle['original_unchanged'],
        'events_records':bundle['events']['statistics']['total_records'],'phases_records':bundle['phases']['statistics']['total_records'],
        'empty_equivalence':bundle['sync']['empty_frame_equivalence'],'event_matches':bundle['sync']['event_match_counts'],
        'cohorts':bundle['sync']['cohorts'],'transitions':bundle['sync']['transition_scenarios'],
        'performance':bundle['performance'],'sync_performance':bundle['sync']['performance'],
        'export_metrics':json.loads((folder/'execution-metrics.json').read_text(encoding='utf-8'))}
    write_json_atomic(root/'verification/F1.3/latest-run.json',result)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
