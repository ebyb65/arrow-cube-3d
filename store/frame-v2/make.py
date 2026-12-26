import asyncio, base64, json
from PIL import Image
from playwright.async_api import async_playwright
S = [('01-tap-slide-clear','Tap. Slide. Clear.','A calm 3D logic puzzle'),
     ('02-turn-the-cube','Turn the cube','Every side hides a move'),
     ('03-find-the-order','Find the right order','Blocked arrows turn red'),
     ('04-bigger-shapes','Bigger shapes','Puzzles grow as you play'),
     ('05-daily-puzzle','Daily puzzle','Keep your streak going'),
     ('06-treasure','Open chests','Coins and helpers as you go'),
     ('07-make-it-yours','Make it yours','Unlock themes')]
ICONS = '''<svg width="15" height="11" viewBox="0 0 15 11"><path d="M7.5 10.5 0.6 3.4a9.8 9.8 0 0 1 13.8 0z" fill="CLR"/></svg>
<svg width="13" height="11" viewBox="0 0 13 11"><rect x="0" y="7" width="2.4" height="4" rx=".6" fill="CLR"/><rect x="3.5" y="5" width="2.4" height="6" rx=".6" fill="CLR"/><rect x="7" y="2.6" width="2.4" height="8.4" rx=".6" fill="CLR"/><rect x="10.5" y="0" width="2.4" height="11" rx=".6" fill="CLR"/></svg>
<svg width="9" height="13" viewBox="0 0 9 13"><rect x="2.5" y="0" width="4" height="1.6" rx=".5" fill="CLR"/><rect x=".6" y="1.4" width="7.8" height="11" rx="1.6" fill="none" stroke="CLR" stroke-width="1.2"/><rect x="2" y="4" width="5" height="7.2" rx=".6" fill="CLR"/></svg>'''
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]
TPL = open('/tmp/mk/frame.html').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':360,'height':640}, device_scale_factor=3)
        for f, t, s in S:
            im = Image.open(f'/tmp/shots/raw/{f}.png').convert('RGB')
            top = im.getpixel((540, 6)); bot = im.getpixel((540, 1913))
            tc = '#1b1f2a' if lum(top) > 140 else '#ffffff'
            data = base64.b64encode(open(f'/tmp/shots/raw/{f}.png','rb').read()).decode()
            html = (TPL.replace('{{T}}', t).replace('{{S}}', s).replace('{{IMG}}', 'data:image/png;base64,'+data)
                       .replace('{{TOP}}', 'rgb%s' % (top,)).replace('{{BOT}}', 'rgb%s' % (bot,))
                       .replace('{{ICONS}}', ICONS.replace('CLR', tc)).replace('{{TC}}', tc)
                       .replace('{{PILL}}', 'rgba(0,0,0,.55)' if lum(bot) > 140 else 'rgba(255,255,255,.75)'))
            await pg.set_content(html); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'/tmp/shots/v2/{f}.png')
            print(f)
        await b.close()
asyncio.run(main())
