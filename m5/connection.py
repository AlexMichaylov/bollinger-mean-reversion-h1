import httpx, os, ssl, certifi
ctx=ssl.create_default_context(cafile=certifi.where())
if os.getenv('MOEX_CA_FILE'):
    ctx.load_verify_locations(os.environ['MOEX_CA_FILE'])
token=os.environ['MOEX_ALGOPACK_KEY'].strip().removeprefix('Bearer ')
if not token: raise ValueError('Missing token')
client=httpx.Client(verify=ctx,timeout=30,headers={'Authorization':'Bearer '+token})
