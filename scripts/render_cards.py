from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps
def render_cards(root, out, lesson_id):
    data=json.loads((root/'lessons'/lesson_id/'cards.json').read_text())
    target=out/'lessons'/lesson_id/'cards'; target.mkdir(parents=True,exist_ok=True)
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
        if lesson_id=='02' and num in ('02','04','05','06'):
            # Original explanatory overlays on authorized reconstruction.
            if num=='02':
                for x in (381,699):
                    d.line((x,125,x,905),fill='#ffbf7c',width=3)
                for y in (385,645):
                    d.line((64,y,1016,y),fill='#ffbf7c',width=3)
            elif num=='04':
                d.rectangle((126,183,954,847),outline='#ffbf7c',width=5)
                for x,y in ((126,183),(954,183),(126,847),(954,847)):
                    d.ellipse((x-10,y-10,x+10,y+10),fill='#ffbf7c')
            elif num=='05':
                d.rectangle((65,126,1015,904),outline='#8dd3da',width=5)
                d.rectangle((224,255,856,775),outline='#ffbf7c',width=5)
            else:
                # Aspect ratio outlines: illustrative centered crops.
                for w,h,col in ((920,690,'#8dd3da'),(690,690,'#f7f1df'),(920,518,'#ffbf7c')):
                    x=540-w//2;y=515-h//2
                    d.rectangle((x,y,x+w,y+h),outline=col,width=5)

        d.rectangle((64,928,140,935),fill='#ffb36c')
        d.text((64,967),title,font=font(86,True),fill='#fff4e6')
        y=1090
        for line in wrap(body,font(42),950,d):
            d.text((64,y),line,font=font(42),fill='#dce5e6');y+=60
        d.text((64,1300),sub,font=font(28),fill='#8dd3da')
        d.line((64,1357,1016,1357),fill='#53606a',width=2)
        d.text((64,1373),f'光影之道 · 第{lesson_id}课',font=font(23),fill='#bfc7cb')
        d.text((1016,1373),'AI 艺术重构 / 教学配图',font=font(21),fill='#bfc7cb',anchor='ra')
        im.save(target/f'{num}.png',optimize=True)
        assert (target/f'{num}.png').stat().st_size>10000
