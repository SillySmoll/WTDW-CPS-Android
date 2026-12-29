#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SillySmoll (West Tennessee Digital Wireless)
"""WTDW branding of the DM-32 web CPS & flasher pages: the WTDW name and logo in the header, the WTDW firmware's
repository in the links, and no donation blocks of the upstream author (credited in the footer and NOTICE instead).
Run after anything regenerates the pages (tools/set_firmware.py rewrites the build stamp only): it is idempotent."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FW_REPO = "https://github.com/SillySmoll/DM32-nxdn-p25_WTNDW"
APP_REPO = "https://github.com/SillySmoll/WTDW-CPS-Android"
CREDIT = ('Based on <a href="https://github.com/donttellmeimcute/dm32-web-cps-flasher">DM32 Web CPS &amp; Flasher</a> '
	  'by lyra XE1POC and <a href="https://github.com/radiofoundry/radiofoundry">RadioFoundry</a>.')


def brand(t):
	t = re.sub(r'static/img/favicon-lyra\.png(\?v=\w+)?', 'static/img/wtdw-180.png', t)
	t = re.sub(r'static/img/lyra\.png(\?v=\w+)?', 'static/img/wtdw-72.png', t)
	t = t.replace('<span>DM32 <b>Web CPS &amp; Flasher</b></span>', '<span>WTDW <b>CPS &amp; Flasher</b></span>')
	# The upstream author's donation buttons and section
	t = re.sub(r'\s*<a class="support-nav"[^>]*>.*?</a>', '', t, flags=re.S)
	t = re.sub(r'\s*<section class="wrap creator-wrap".*?</section>\s*</div>\s*</div>\s*</section>', '', t, flags=re.S)
	t = re.sub(r'\s*<div class="footer-support">.*?</div>', '', t, flags=re.S)
	t = re.sub(r'\s*<a class="[^"]*"[^>]*href="https://(ko-fi\.com|throne\.com|boosty\.to)/lyraarsgoetia"[^>]*>.*?</a>', '', t, flags=re.S)
	t = re.sub(r'<p><a href="[^"]*flash/(rt1000|rt950|ic705)/[^"]*">.*?</a></p>\s*', '', t, flags=re.S)
	t = t.replace('<p>Thanks to W5ADH for helping with the flasher’s new look.</p>', '<p>' + CREDIT + '</p>')
	t = t.replace('<p>Gracias a W5ADH por ayudar con el nuevo aspecto del flasher.</p>', '<p>' + CREDIT + '</p>')
	t = t.replace('https://github.com/donttellmeimcute/DM32-nxdn-p25/commits/main', FW_REPO + '/releases')
	t = t.replace('https://github.com/donttellmeimcute/DM32-nxdn-p25', FW_REPO)
	t = t.replace('https://github.com/donttellmeimcute/dm32-web-cps-flasher">Site source', APP_REPO + '">Site source')
	t = t.replace('https://github.com/donttellmeimcute/dm32-web-cps-flasher">Código del sitio', APP_REPO + '">Código del sitio')
	t = t.replace('https://donttellmeimcute.github.io/dm32-web-cps-flasher', 'https://sillysmoll.github.io/WTDW-CPS-Android')
	t = t.replace('NXDN-P25-DM32', 'WTDW DM-32').replace('Open25-DM32', 'WTDW DM-32')
	t = t.replace('Install NXDN-P25 firmware.', 'Install WTDW DM-32 firmware.')
	t = t.replace('Instala el firmware NXDN-P25.', 'Instala el firmware WTDW DM-32.')
	# The app runs these pages on a phone: the cable through USB OTG, a computer's Chrome or Edge otherwise
	t = t.replace('Needs Chrome or Edge on a desktop computer (Web Serial) and the radio&#x27;s programming cable.',
		      'On Android: the radio&#x27;s programming cable through a USB OTG adapter. On a computer: Chrome or Edge.')
	t = t.replace('Choose your radio and hardware variant. Use Chrome or Edge on a desktop computer.',
		      'Choose your radio and hardware variant. On a phone, connect the programming cable with a USB OTG adapter.')
	return t


def main():
	for p in ROOT.rglob('*.html'):
		if any(part in ('.git', 'generator', 'firmware', 'node_modules') for part in p.parts):
			continue
		t = p.read_text(encoding='utf-8')
		n = brand(t)
		if n != t:
			p.write_text(n, encoding='utf-8')
			print('branded', p.relative_to(ROOT))


if __name__ == '__main__':
	main()
