from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps
def render_cards(root, out):
    data=json.loads((root/'lessons/01/cards.json').read_text())
    target=out/'lessons/01/cards'; target.mkdir(parents=True,exist_ok=True)
    fontroot=Path('/usr/share/fonts/opentype/noto')
    def font(size,bold=False):
        return ImageFont.truetype(str(fontroot/('NotoSansCJK-Bold.ttc' if bold else 'NotoSansCJK-Regular.ttc')),size,index=2)
    def wrap(text,f,width,d):
        lines=[]; line=''
        for ch in text:
            if line and d.textlength(line+ch,font=f)>width:
                lines.append(line);line=ch
            else: line+=ch
        if line:lines.append(line)
        return lines
    for num,title,body,asset,sub in data:
        im=Image.new('RGB',(1080,1440),'#111820'); d=ImageDraw.Draw(im)
        d.text((64,57),'LIGHT & LENS  /  FOUNDATION',font=font(24,True),fill='#ffb36c')
        d.text((1015,50),num,font=font(44,True),fill='#8dd3da',anchor='ra')
        photo=ImageOps.fit(Image.open(root/f'site/assets/{asset}.webp').convert('RGB'),(952,780),method=Image.Resampling.LANCZOS)
        im.paste(photo,(64,125))
        d.rectangle((64,928,140,935),fill='#ffb36c')
        d.text((64,967),title,font=font(86,True),fill='#fff4e6')
        y=1090
        for line in wrap(body,font(42),950,d):
            d.text((64,y),line,font=font(42),fill='#dce5e6');y+=60
        d.text((64,1300),sub,font=font(28),fill='#8dd3da')
        d.line((64,1357,1016,1357),fill='#53606a',width=2)
        d.text((64,1373),'光影之道 · 01 看见光',font=font(23),fill='#bfc7cb')
        d.text((1016,1373),'AI 艺术重构 / 教学配图',font=font(21),fill='#bfc7cb',anchor='ra')
        im.save(target/f'{num}.png',optimize=True)
        assert (target/f'{num}.png').stat().st_size>10000
