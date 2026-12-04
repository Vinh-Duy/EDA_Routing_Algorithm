#!/usr/bin/env python3
import argparse, hashlib, json, os, tempfile


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(65536),b''): h.update(chunk)
    return h.hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()


def campaign_fingerprint(campaign):
    base={k:v for k,v in campaign.items() if k not in ('fingerprint','campaign_fingerprint')}
    return hashlib.sha256(canonical(base)).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='command',required=True)
    create=sub.add_parser('create-disposable')
    create.add_argument('--campaign',required=True)
    create.add_argument('--output',required=True)
    verify=sub.add_parser('verify')
    verify.add_argument('--authorization',required=True)
    verify.add_argument('--campaign',required=True)
    args=parser.parse_args()
    campaign=json.load(open(args.campaign))
    if args.command=='create-disposable':
        fingerprint=campaign_fingerprint(campaign)
        auth={'mode':'disposable-test-only','approved':True,'campaign_fingerprint':fingerprint,
              'protocol_version':campaign.get('protocol_version')}
        fd,tmp=tempfile.mkstemp(prefix='.auth-',dir=os.path.dirname(args.output) or '.')
        with os.fdopen(fd,'w') as f:
            json.dump(auth,f,indent=2,sort_keys=True); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,args.output)
        print(json.dumps({'campaign_fingerprint':fingerprint,'authorization':args.output},sort_keys=True))
    else:
        auth=json.load(open(args.authorization))
        expected=campaign_fingerprint(campaign)
        ok=(auth.get('approved') is True and auth.get('campaign_fingerprint')==expected and
            auth.get('protocol_version')==campaign.get('protocol_version'))
        print(json.dumps({'valid':ok,'campaign_fingerprint':expected},sort_keys=True))
        raise SystemExit(0 if ok else 1)

if __name__=='__main__': main()
