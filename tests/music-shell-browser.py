"""Radio is absent; public navigation never starts radio playback or requests."""
import os
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

ORIGIN = 'http://127.0.0.1:4177'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
    for width in (360, 390, 1440):
        context = browser.new_context(viewport={'width': width, 'height': 900})
        radio_requests = []
        def route(request):
            url = request.request.url
            host = urlparse(url).hostname or ''
            if 'radiorecord' in host or 'hostingradio' in host:
                radio_requests.append(url)
                request.fulfill(status=200, content_type='text/html', body='<title>Official station fixture</title>')
            elif urlparse(url).path in ('/wall/', '/classifieds/'):
                request.fulfill(status=200, content_type='text/html', body='<h1>Раздел города</h1><a href="/#/home">Главная</a><a href="/classifieds/">Объявления</a>')
            elif url.startswith(ORIGIN + '/'):
                request.continue_()
            else:
                request.abort()
        context.route('**/*', route)
        page = context.new_page()
        page.add_init_script("window.__radioAudioCount=0;window.Audio=class{constructor(){window.__radioAudioCount++;throw Error('Embedded radio must not be created')}}")
        page.goto(ORIGIN + '/#/home')
        page.locator('.city-home').wait_for()
        cookies = page.get_by_role('button', name='Только необходимые', exact=True)
        if cookies.is_visible():
            cookies.click()
        expect(page.locator('.music-launch')).to_have_count(0)
        expect(page.get_by_role('link',name='Радио',exact=True)).to_have_count(0)
        assert not radio_requests
        assert page.evaluate('window.__radioAudioCount') == 0
        expect(page.locator('#music-player')).to_have_count(0)
        page.get_by_role('button', name='Места', exact=True).click()
        expect(page.locator('.app-shell')).to_have_attribute('data-section', 'places')
        page.add_script_tag(path='host-public/ui/site-shell.js')
        page.evaluate("location.hash = '#/friends'")
        page.evaluate("window.ryadomOpenSection('/wall/?post=example')")
        wall = page.locator('.ryadom-shell-iframe')
        expect(wall).to_have_attribute('src', '/wall/?post=example&ryadom_embed=1')
        page.reload()
        page.add_script_tag(path='host-public/ui/site-shell.js')
        expect(wall).to_have_attribute('src', '/wall/?post=example&ryadom_embed=1')
        page.go_back()
        expect(wall).to_have_count(0)
        assert page.url.endswith('#/friends')
        page.go_forward()
        expect(wall).to_have_attribute('src', '/wall/?post=example&ryadom_embed=1')
        dialog = page.get_by_role('dialog', name='Городской раздел Встречай')
        expect(dialog).to_be_visible()
        page.frame_locator('.ryadom-shell-iframe').get_by_role('link', name='Объявления', exact=True).click()
        expect(page.locator('.ryadom-shell-iframe')).to_have_attribute('src', '/classifieds/?ryadom_embed=1')
        page.frame_locator('.ryadom-shell-iframe').get_by_role('link', name='Главная', exact=True).click()
        expect(dialog).to_have_count(0)
        assert page.evaluate('window.__radioAudioCount') == 0
        assert not radio_requests
        print('PASS', width, 'radio absent; no autoplay/stream/third-party requests; public section navigation')
        context.close()
    browser.close()
