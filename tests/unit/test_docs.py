import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(ROOT, 'skills', 'js-reverse', 'SKILL.md')
REFS = os.path.join(ROOT, 'skills', 'js-reverse', 'references')


def test_frontmatter_and_refs():
    text = open(SKILL, encoding='utf-8').read()
    assert text.startswith('---\nname: js-reverse\n')
    for m in re.finditer(r'references/[A-Za-z0-9_-]+\.md', text):
        assert os.path.isfile(os.path.join(ROOT, 'skills', 'js-reverse', m.group(0))), m.group(0)


def test_every_reference_registered():
    routing = open(os.path.join(REFS, 'routing.md'), encoding='utf-8').read()
    for name in sorted(os.listdir(REFS)):
        if name.endswith('.md'):
            assert name in routing, name
