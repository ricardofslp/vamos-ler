import asyncio, json, subprocess, sys
from playwright.async_api import async_playwright
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8790','-d','/home/claude/vamos-ler'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    await asyncio.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('http://localhost:8790/index.html'); await pg.wait_for_timeout(1500)
        ks=await pg.evaluate("()=>{const out=new Set(); for(const l of ['pt']){ const L=speakables(l); (Array.isArray(L)?L:[...L.values()]).forEach(o=>out.add(o.key)); } return [...out];}")
        await b.close()
    srv.terminate(); json.dump(ks,open('/home/claude/kore/keys_ler.json','w'),ensure_ascii=False); print(len(ks))
asyncio.run(main())
