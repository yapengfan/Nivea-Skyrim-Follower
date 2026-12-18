"""Render a file:// compatible bilingual audition page from verified source metadata."""
from html import escape
from prepare import ROOT, IDS, EXTRA, VOICES, read_table

TEXT = {r['LineID']: r for r in read_table(ROOT / 'lines.tsv')}
SECONDS = {r['path']: float(r['seconds']) for r in read_table(ROOT / 'wave-check.tsv')}
TITLES = ['初次相遇 · 友善平和', '原地等待 · 关切', '进入战斗 · 果断短促',
          '学习魔法 · 沉静温和', '山间旅途 · 含蓄幽默', '陌生人的经历 · 温柔长句']
LABELS = {'Natural': 'A　自然', 'Reserved': 'B　克制 · 略慢'}


def player(line, profile):
    path = f'{profile}/{line}.wav'
    assert (ROOT / path).is_file()
    label = f'{profile}-{line}'
    return f"""<div><div id="{label}" class="label">{LABELS[profile]} <span>{SECONDS[path]:.2f} 秒</span></div>
<audio controls preload="metadata" aria-labelledby="{label}" src="{path}"></audio></div>"""


def section(i, line):
    voices = VOICES if line in IDS else VOICES[:1]
    controls = ''.join(player(line, profile) for profile in voices)
    return f"""<section>
<h3><strong>{i+1:02d}</strong> {TITLES[i]} <code>{line}</code></h3>
<blockquote lang="en-US">{escape(TEXT[line]['EN'], quote=False)}</blockquote>
<p>{escape(TEXT[line]['ZH'])}</p>
<div class="pair">{controls}</div>
</section>"""


if __name__ == '__main__':
    template = (ROOT / 'audition.template').read_text(encoding='utf-8')
    page = template.replace('<!--DUAL-->', '\n'.join(section(i, line) for i, line in enumerate(IDS)))
    page = page.replace('<!--SINGLE-->', '\n'.join(section(i, line) for i, line in enumerate(EXTRA, start=3)))
    assert page.count('<audio ') == 9
    (ROOT / 'index.html').write_text(page, encoding='utf-8')
