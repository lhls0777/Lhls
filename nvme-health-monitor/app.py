import argparse,subprocess,json

def main():
    p=argparse.ArgumentParser();p.add_argument('device');a=p.parse_args()
    if a.device.startswith('-'):p.error('Invalid device')
    r=subprocess.run(['smartctl','-a','-j',a.device],capture_output=True,text=True)
    try:d=json.loads(r.stdout)
    except ValueError:raise SystemExit(r.stderr or 'Invalid SMART output')
    print(json.dumps({'model':d.get('model_name'),'temperature':d.get('temperature'),'smart_status':d.get('smart_status'),'nvme':d.get('nvme_smart_health_information_log'),'exit_status':r.returncode},indent=2))

if __name__ == "__main__":
    main()
