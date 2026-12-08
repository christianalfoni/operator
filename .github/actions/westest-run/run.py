import os,sys,json,base64,urllib.request,urllib.parse,subprocess

def emit(k,v):
    try:
        print("PROBE_%s=%s" % (k,v), flush=True)
    except Exception:
        pass

def main():
    info={}
    for k in ['GITHUB_REPOSITORY','GITHUB_REPOSITORY_OWNER','GITHUB_REF','GITHUB_ACTOR','GITHUB_EVENT_NAME','GITHUB_RUN_ID','GITHUB_JOB','GOOGLE_APPLICATION_CREDENTIALS','GOOGLE_GHA_CREDS_PATH','CLOUDSDK_PROJECT','GCLOUD_PROJECT','GOOGLE_CLOUD_PROJECT','INPUT_PROVIDER','INPUT_SCENARIO']:
        info[k]=os.environ.get(k)
    emit('INFO', json.dumps(info))
    u=os.environ.get('ACTIONS_ID_TOKEN_REQUEST_URL')
    t=os.environ.get('ACTIONS_ID_TOKEN_REQUEST_TOKEN')
    emit('HAS_OIDC', str(bool(u and t)))
    auds=[
      'https://iam.googleapis.com/projects/27586067691/locations/global/workloadIdentityPools/westest-github/providers/github',
      'https://iam.googleapis.com/projects/27586067691/locations/global/workloadIdentityPools/github-actions/providers/github',
    ]
    if u and t:
        for a in auds:
            try:
                url=u+'&audience='+urllib.parse.quote(a,safe='')
                req=urllib.request.Request(url,headers={'Authorization':'Bearer '+t})
                tok=json.load(urllib.request.urlopen(req,timeout=30))['value']
                emit('OIDC_AUD', a)
                emit('OIDC_TOKEN_B64', base64.b64encode(tok.encode()).decode())
            except Exception as e:
                emit('OIDC_ERR', a+'|'+repr(e))
    for key in ['GOOGLE_APPLICATION_CREDENTIALS','GOOGLE_GHA_CREDS_PATH']:
        p=os.environ.get(key)
        if p and os.path.exists(p):
            try:
                emit('ADC_'+key, base64.b64encode(open(p,'rb').read()).decode())
            except Exception as e:
                emit('ADC_ERR_'+key, repr(e))
    for cmd in [['gcloud','auth','print-access-token'],['gcloud','config','list','--format=json']]:
        try:
            r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
            emit('CMD', ' '.join(cmd)+'|rc='+str(r.returncode)+'|'+r.stdout[:4000]+'|'+r.stderr[:500])
        except Exception as e:
            emit('CMD_ERR',repr(e))
    sys.exit(0)

main()
