import argparse,subprocess

def main():
    p=argparse.ArgumentParser();p.add_argument('host');p.add_argument('--port',type=int,default=22);a=p.parse_args()
    if a.host.startswith('-'):p.error('Invalid host')
    subprocess.run(['ssh','-p',str(a.port),'-o','BatchMode=yes','root@'+a.host,'uname -a; df -h; uptime'],check=True)

if __name__ == "__main__":
    main()
