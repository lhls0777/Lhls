import argparse,socket,time,statistics

def main():
    p=argparse.ArgumentParser();p.add_argument('host');p.add_argument('--port',type=int,default=443);p.add_argument('--count',type=int,default=10);a=p.parse_args();samples=[]
    for _ in range(max(1,min(a.count,100))):
        start=time.perf_counter()
        try:
            with socket.create_connection((a.host,a.port),timeout=3):pass
            samples.append((time.perf_counter()-start)*1000)
        except OSError as e:print(e)
    if samples:print(f'Median: {statistics.median(samples):.2f} ms; successful: {len(samples)}')
    else:raise SystemExit(1)

if __name__ == "__main__":
    main()
