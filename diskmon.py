#!/usr/bin/env python3
"""diskmon - Monitor disk usage with threshold alerts."""
import os, argparse, json, time, sys

def get_disk_usage(path='/'):
    st = os.statvfs(path)
    total = st.f_blocks * st.f_frsize
    free = st.f_bavail * st.f_frsize
    used = total - (st.f_bfree * st.f_frsize)
    return {'total': total, 'used': used, 'free': free, 'percent': (used/total)*100 if total else 0}

def fmt(b):
    for u in ['B','KB','MB','GB','TB']:
        if b < 1024: return f"{b:.1f}{u}"
        b /= 1024

def find_large(path, top=10, min_size=1048576):
    files = []
    for root, dirs, fnames in os.walk(path):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for f in fnames:
            fp = os.path.join(root, f)
            try:
                sz = os.path.getsize(fp)
                if sz >= min_size:
                    files.append((sz, fp))
            except OSError:
                pass
    files.sort(reverse=True)
    return files[:top]

def main():
    p = argparse.ArgumentParser(description='Disk usage monitor')
    sub = p.add_subparsers(dest='cmd')
    
    st = sub.add_parser('status', help='Show disk usage')
    st.add_argument('path', nargs='?', default='/')
    
    lg = sub.add_parser('large', help='Find largest files')
    lg.add_argument('path', nargs='?', default='.')
    lg.add_argument('-n', '--top', type=int, default=10)
    lg.add_argument('--min', default='1M', help='Min size (e.g. 10M, 1G)')
    
    wt = sub.add_parser('watch', help='Watch disk usage')
    wt.add_argument('path', nargs='?', default='/')
    wt.add_argument('-i', '--interval', type=int, default=60)
    wt.add_argument('-t', '--threshold', type=float, default=90)
    
    args = p.parse_args()
    if not args.cmd:
        args.cmd = 'status'; args.path = '/'

    if args.cmd == 'status':
        u = get_disk_usage(args.path)
        bar_len = 40
        filled = int(bar_len * u['percent'] / 100)
        bar = '█' * filled + '░' * (bar_len - filled)
        print(f"Path: {args.path}")
        print(f"[{bar}] {u['percent']:.1f}%")
        print(f"Used:  {fmt(u['used'])} / {fmt(u['total'])}")
        print(f"Free:  {fmt(u['free'])}")
    elif args.cmd == 'large':
        size_map = {'K':1024,'M':1048576,'G':1073741824}
        min_s = int(args.min[:-1]) * size_map.get(args.min[-1].upper(), 1) if args.min[-1].isalpha() else int(args.min)
        files = find_large(args.path, args.top, min_s)
        for sz, fp in files:
            print(f"{fmt(sz):>10}  {fp}")
    elif args.cmd == 'watch':
        print(f"Watching {args.path} (threshold: {args.threshold}%)")
        while True:
            u = get_disk_usage(args.path)
            status = "⚠️  ALERT" if u['percent'] >= args.threshold else "✓"
            print(f"[{time.strftime('%H:%M:%S')}] {u['percent']:.1f}% ({fmt(u['free'])} free) {status}")
            time.sleep(args.interval)

if __name__ == '__main__':
    main()
