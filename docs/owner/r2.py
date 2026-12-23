import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files','--no-sandbox'])
        pg=await b.new_page(); await pg.goto('file:///home/claude/rep/report.html'); await pg.wait_for_timeout(800)
        await pg.pdf(path='/home/claude/rep/Kundli App Sanshodhan Ahval.pdf',format='A4',print_background=True,prefer_css_page_size=True)
        await b.close()
asyncio.run(main())
