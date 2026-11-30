"""Explicit Body Pose analysis; approved sample gate precedes optional full download."""
import argparse
import json
import time
from .catalog import cache_root,load_catalog,write_json_atomic
from .pose_contracts import PoseConfig
from .pose_download import resolve_pose,download_pose
from .pose_pipeline import run_pose,save_pose


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--match',required=True)
    parser.add_argument('--scope',choices=['sample','full'],default='sample')
    parser.add_argument('--download-confirmed',action='store_true')
    parser.add_argument('--bin-seconds',type=int,choices=[1,5,10],default=5)
    parser.add_argument('--error-thresholds-cm',default='10,20,40')
    parser.add_argument('--segment-change-review-m',type=float,default=.2)
    args=parser.parse_args();root=cache_root();_,manifest,tree,_=load_catalog(root)
    config=PoseConfig(bin_seconds=args.bin_seconds,error_thresholds_cm=tuple(float(x) for x in args.error_thresholds_cm.split(',')),
                      segment_change_review_m=args.segment_change_review_m)
    last=[0.0]
    def progress(stage,n,total):
        now=time.monotonic()
        if now-last[0]>=10:
            last[0]=now;print(json.dumps({'stage':stage,'processed_bytes':n,'total_bytes':total}),flush=True)
    if args.download_confirmed:
        if args.scope!='full':parser.error('Download confirmation requires --scope full')
        sample=run_pose(args.match,manifest,tree,root,scope='sample',config=config,progress=progress)
        save_pose(sample,root)
        if not sample['stage_a']['approved']:raise ValueError('Stage A failed; no full download')
        source=resolve_pose(args.match,manifest,tree)
        print(json.dumps({'confirmed_download':source['expected'],'immutable_revision':source['revision']}),flush=True)
        _,receipt=download_pose(args.match,manifest,tree,root,allowed_match_ids={args.match},confirmed=True,prepared=source,progress=progress)
        write_json_atomic(root/f'verification/F1.4/download-{args.match}.json',receipt)
    bundle=run_pose(args.match,manifest,tree,root,scope=args.scope,config=config,progress=progress)
    folder=save_pose(bundle,root)
    result={'match_id':args.match,'scope':args.scope,'output_directory':str(folder),'status':bundle['status'],
        'count_exact':bundle['count_exact'],'original_unchanged':bundle['original_unchanged'],'stage_a':bundle['stage_a'],
        'counts':bundle['quality']['counts'],'unique_players':bundle['quality']['unique_players'],
        'sync_counts':bundle['quality']['sync']['counts'],'issues':bundle['quality']['issues'],
        'performance':bundle['performance'],'quality_performance':bundle['quality']['performance'],
        'export_metrics':json.loads((folder/'execution-metrics.json').read_text())}
    write_json_atomic(root/f'verification/F1.4/{args.scope}-run.json',result)
    print(json.dumps(result,indent=2),flush=True)
    if not bundle['count_exact'] or bundle['status']=='FAIL' or args.scope=='sample' and not bundle['stage_a']['approved']:
        raise SystemExit(2)


if __name__=='__main__':
    try:main()
    except (KeyboardInterrupt,InterruptedError):raise SystemExit('Cancelled; originals preserved, no new result certified')
