#!/usr/bin/env python3
"""Find the training data in whatever form Kaggle attached it and unpack it into one folder.

Handles: ld-*/lp-*.tar files anywhere under /kaggle/input (following links), archives Kaggle already unpacked
into folders, and plain design folders (<seed>/meta.json). Prints a short map of /kaggle/input so a failed
run shows exactly where things are. Designs = seeds < 1,000,000, photo posters = seeds >= 1,000,000.

  python3 tools/layerdata/kaggle_inputs.py [--out /kaggle/temp/ld] [--need designs,photos]
"""
import argparse, os, sys, tarfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='/kaggle/input')
    ap.add_argument('--out', default='/kaggle/temp/ld')
    ap.add_argument('--need', default='designs,photos')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    print('== what is attached ==')
    tars, metas, shown = [], 0, 0
    for dp, dn, fn in os.walk(a.root, followlinks=True):
        depth = dp[len(a.root):].count(os.sep)
        if depth <= 4 and shown < 40 and not os.path.basename(dp).isdigit():
            ex = [f for f in fn if not f.endswith('.webp')][:6]
            print(f'{dp}  ({len(dn)} folders, {len(fn)} files) {ex}')
            shown += 1
        for f in fn:
            if f.endswith('.tar') and (f.startswith('ld-') or f.startswith('lp-')):
                tars.append(os.path.join(dp, f))
            elif f == 'meta.json':
                metas += 1
                d = dp
                dst = os.path.join(a.out, os.path.basename(d))
                if os.path.basename(d).isdigit() and not os.path.exists(dst):
                    os.symlink(d, dst)
        dn[:] = [d for d in dn if not d.isdigit()]   # don't walk into every single design folder
        # but do look one level into numbered folders for meta.json (unpacked archives)
        for d in os.listdir(dp) if os.path.isdir(dp) else []:
            p = os.path.join(dp, d)
            if d.isdigit() and os.path.exists(os.path.join(p, 'meta.json')):
                dst = os.path.join(a.out, d)
                if not os.path.exists(dst):
                    os.symlink(p, dst)
                metas += 1
    for t in sorted(set(tars)):
        print('unpacking', t, flush=True)
        with tarfile.open(t) as tf:
            tf.extractall(a.out, filter='data') if sys.version_info >= (3, 12) else tf.extractall(a.out)
    names = os.listdir(a.out)
    nd = sum(1 for d in names if d.isdigit() and int(d) < 1000000)
    npost = sum(1 for d in names if d.isdigit() and int(d) >= 1000000)
    print(f'== ready: {nd} designs + {npost} photo posters ({len(set(tars))} archives, {metas} unpacked folders found) ==')
    need = set(a.need.split(','))
    bad = []
    if 'designs' in need and not nd:
        bad.append('designs (add the step 1 notebook, e.g. shoof-layer-data, whose Output has ld-00.tar ...)')
    if 'photos' in need and not npost:
        bad.append('photo posters (add shoof-photo-data, whose Output has lp-00.tar ...)')
    if bad:
        sys.exit('MISSING: ' + '; '.join(bad) + '. The map above shows what Kaggle attached.')


if __name__ == '__main__':
    main()
