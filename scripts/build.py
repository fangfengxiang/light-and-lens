from pathlib import Path
import json, shutil, re
root=Path(__file__).resolve().parents[1]
data=root/'data'; out=root/'dist'
L=json.loads((data/'curriculum.json').read_text()); R=json.loads((data/'resources.json').read_text()); C=json.loads((data/'image-credits.json').read_text())
assert len(L)==40 and len({x['id'] for x in L})==40
assert all(k in R for x in L for k in x['refs'])
assert len(C)==5
if out.exists(): shutil.rmtree(out)
out.mkdir(); shutil.copytree(root/'site/assets',out/'assets')
for c in C.values(): assert (out/c['path']).is_file()
html=(root/'site/index.template.html').read_text()
for marker,value in [('__CURRICULUM_JSON__',L),('__RESOURCES_JSON__',R)]:
 assert html.count(marker)==1
 html=html.replace(marker,json.dumps(value,ensure_ascii=False).replace('</','<\\/'))
(out/'index.html').write_text(html); (out/'.nojekyll').touch()
for name in ['curriculum','resources','image-credits']: shutil.copy(data/f'{name}.json',out/f'{name}.json')
for tag in re.findall(r'<img\b[^>]*>',html):
 src=re.search(r'src="([^"]+)"',tag)
 if src: assert (out/src[1]).is_file(),src[1]
assert '__CURRICULUM_JSON__' not in html and '__RESOURCES_JSON__' not in html
assert html.index('<dialog id="viewer">') < html.index('<script>')
# Copy published lesson sources and render downloadable PNG assets.
for lesson in sorted((root/'lessons').iterdir()):
 if not lesson.is_dir(): continue
 target=out/'lessons'/lesson.name
 shutil.copytree(lesson,target,ignore=shutil.ignore_patterns('cards.json'))
from render_cards import render_cards
for lesson in sorted((root/'lessons').iterdir()):
 if (lesson/'cards.json').is_file():
  render_cards(root,out,lesson.name)
  expected=json.loads((lesson/'cards.json').read_text())
  assert len(list((out/'lessons'/lesson.name/'cards').glob('*.png')))==len(expected)
for item in L:
 if item.get('url'): assert (out/item['url']/'index.html').is_file()
# Publish personal photography collection and validate all local image references.
shutil.copytree(root/'site/collection',out/'collection')
catalog=json.loads((out/'collection/catalog.json').read_text())
assert len({x['id'] for x in catalog})==len(catalog)
for work in catalog:
 for key in ('original','display','analysis','alternative'):
  if work.get(key): assert (out/'collection/images'/work[key]).is_file(),work[key]
 assert (out/'lessons'/work['lesson']/'index.html').is_file()
print(f'Built {len(L)} lessons, {len(R)} references, {len(C)} gallery assets into dist/')
