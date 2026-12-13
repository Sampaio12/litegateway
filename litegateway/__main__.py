import argparse
from .config import load_config, default_config
from .gateway import Gateway
def main():
    p=argparse.ArgumentParser(prog="litegateway", description="Lightweight zero-dependency API gateway")
    p.add_argument("--config", help="Path to a JSON config file")
    a=p.parse_args()
    cfg=load_config(a.config) if a.config else default_config()
    Gateway(cfg).serve_forever()
if __name__=="__main__": main()
