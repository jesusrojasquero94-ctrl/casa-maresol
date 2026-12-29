"""Abre todos los sitios publicados en un navegador con 3D y comprueba que la maqueta carga y dibuja."""
import asyncio, sys
from playwright.async_api import async_playwright
B='https://tour.qiuagency.com/'; S=['','villa-coralina/','penthouse-ambar/','nocturna-41/','estudio-mural/','suite-marea/','casa-mandarina/','casa-duna/','casa-kumo/','casa-jazmin/','isla-marina/']
async def main():
    mal=0
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for i,s in enumerate(S):
            movil=i%2; g=await b.new_page(viewport={'width':390,'height':780} if movil else {'width':1280,'height':760}); err=[]
            g.on('pageerror',lambda e:err.append(str(e)[:200])); g.on('response',lambda r:err.append(f'{r.status} {r.url}') if r.status>=400 else None)
            await g.goto(B+s+'?lang=en'); ok=False
            for _ in range(160):
                ok=await g.evaluate('!!window.__tour&&__tour.S.cut>50')
                if ok: break
                await asyncio.sleep(.5)
            await g.evaluate("scrollTo({top:(document.querySelector('#tour').offsetHeight-innerHeight)*.97,behavior:'instant'})")
            for _ in range(60):
                await asyncio.sleep(.5)
                if ok and await g.evaluate('__tour.S.lum>.95&&__tour.S.m===0'): break
            r=await g.evaluate("({m:__tour?.S.m,luz:__tour?.S.lum,puntos:__tour?.KEYS.length,ancho:document.documentElement.scrollWidth-innerWidth})") if ok else None
            await g.evaluate("scrollTo({top:0,behavior:'instant'})"); await asyncio.sleep(1); await g.click('#start'); await asyncio.sleep(6); entro=await g.evaluate("document.body.classList.contains('in')&&!document.querySelector('#gate').open"); bien=ok and not err and r['m']==0 and r['luz']>.9 and r['ancho']<=0 and entro; mal+=not bien
            print('OK  ' if bien else 'MAL ', '/'+s, r, 'entra sin pase:',entro, err[:3],flush=True); await g.close()
        await b.close()
    sys.exit(mal>0)
asyncio.run(main())
