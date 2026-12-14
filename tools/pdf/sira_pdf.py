"""يبني كتاب PDF لكل قصة في مكتبة السيرة: غلاف (الاسم والشعار والمصمم والتاريخ)، إهداء، كلمة، فهرس، النص، المصادر.
الاستعمال: python3 tools/pdf/sira_pdf.py OUTDIR [k1 k2 ...]   (بلا مفاتيح = الكل)"""
import json, os, sys, html, re, datetime, math
from weasyprint import HTML

HERE = os.path.dirname(os.path.abspath(__file__))
SIRA = os.path.join(HERE, '..', '..', 'sira')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'dist'
ONLY = sys.argv[2:]
os.makedirs(OUT, exist_ok=True)

DESIGNER = 'م. مسلم هاني صادق'
APP = 'خادم العترة'
SITE = 'alariqyaljryh5-code.github.io/khadim-alitra-site'
DEDICATION = ('إلى مولانا صاحب العصر والزمان<br>(عجّل الله تعالى فرجه الشريف)،<br>'
              'وإلى كلّ محبٍّ لمحمدٍ وآل محمد (صلوات الله عليهم)،<br>'
              'أُهدي هذا العمل المتواضع،<br>راجياً من الله القبول،<br>ومن القارئ الكريم الدعاء.')
PART_PAGES = 700           # حدّ تقريبي لعدد صفحات الجزء (بصفحات المصدر)
CH_PER_PAGE = 1500

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR)
ORD = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر', 'الحادي عشر', 'الثاني عشر']
GM = ['كانون الثاني', 'شباط', 'آذار', 'نيسان', 'أيار', 'حزيران', 'تموز', 'آب', 'أيلول', 'تشرين الأول', 'تشرين الثاني', 'كانون الأول']
HM = ['محرّم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان', 'شهر رمضان', 'شوّال', 'ذو القعدة', 'ذو الحجّة']

def dates():
    t = datetime.date.today()
    g = f'{ar(t.day)} {GM[t.month-1]} {ar(t.year)}م'
    try:
        from hijridate import Gregorian
        h = Gregorian(t.year, t.month, t.day).to_hijri()
        return f'{ar(h.day)} {HM[h.month-1]} {ar(h.year)}هـ', g
    except Exception:
        return '', g

MIR=str.maketrans({'(':')',')':'(','[':']',']':'[','{':'}','}':'{','«':'»','»':'«'})
def esc(s): return html.escape(str(s or ''), quote=False)
def escl(s): return html.escape(str(s or ''), quote=False)

import base64
_svg = open(os.path.join(HERE, 'emblem.svg'), encoding='utf-8').read().replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg" width="256" height="256"')
_EMBSRC = 'data:image/svg+xml;base64,' + base64.b64encode(_svg.encode()).decode()
def emb(mm): return f'<img alt="" style="width:{mm}mm;height:{mm}mm;display:block;margin:0 auto" src="{_EMBSRC}">'

CSS = """
@font-face{font-family:KA;font-weight:400;src:url(FONTDIR/amiri-ar-400.ttf);unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+200C-200F,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FEFC}
@font-face{font-family:KA;font-weight:700;src:url(FONTDIR/amiri-ar-700.ttf);unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+200C-200F,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FEFC}
@font-face{font-family:KAL;font-weight:400;src:url(FONTDIR/amiri-latin-400.ttf)}
@font-face{font-family:KAL;font-weight:700;src:url(FONTDIR/amiri-latin-700.ttf)}
@page{size:A5;margin:17mm 15mm 18mm 15mm;
 @top-center{content:string(bt);font-family:KA,KAL;font-size:8.5pt;color:#8b7442;border-bottom:.4pt solid #d8c48f;width:100%;padding-bottom:2mm}
 @bottom-center{content:counter(page,arabic-indic);font-family:KA,KAL;font-size:10pt;color:#8b6a1e}}
@page cover{margin:0;background:#0b3d31;@top-center{content:none;border:0}@bottom-center{content:none}}
@page back{margin:0;background:#04130e;@top-center{content:none;border:0}@bottom-center{content:none}}
@page plain{@top-center{content:none;border:0}@bottom-center{content:none}}
html{font-family:KA,KAL;font-size:11.5pt;line-height:1.95;color:#1d1a14;direction:rtl}
body{margin:0}
.cover{page:cover;height:210mm;position:relative;background:radial-gradient(circle at 50% 28%,#13795d 0%,#0b3d31 48%,#04130e 100%);color:#f3d98c;text-align:center;page-break-after:always;overflow:hidden}
.cover .f1{position:absolute;inset:7mm;border:1.6pt solid #d9b45a}
.cover .f2{position:absolute;inset:9.5mm;border:.5pt solid #d9b45a}
.cover .emb{margin:0 auto 8mm;padding-top:30mm}
.cover p{text-align:center}
.cover .lib{font-size:10.5pt;letter-spacing:.5pt;color:#e9d29a;margin:0}
.cover h1{font-size:27pt;line-height:1.5;margin:6mm 14mm 2mm;color:#f6dc94;font-weight:700}
.cover .sub{font-size:13pt;color:#fff3cf;margin:0 14mm}
.cover .part{display:inline-block;margin-top:6mm;padding:1mm 7mm;border:.8pt solid #d9b45a;border-radius:4mm;font-size:12pt;color:#f6dc94}
.cover .orn{color:#d9b45a;font-size:14pt;margin:7mm 0 3mm}
.cover .meta{position:absolute;left:0;right:0;bottom:22mm;font-size:10.5pt;color:#efe0b5;line-height:1.9}
.cover .meta b{color:#f6dc94}
.plain{page:plain;page-break-after:always;text-align:center}
.ded{padding-top:52mm;font-size:14pt;line-height:2.3;color:#3d2f12}
.ded h2,.intro h2{font-size:17pt;color:#0b3d31;margin:0 0 6mm}
.orn2{color:#b8862b;font-size:13pt;margin:6mm 0}
.intro{text-align:justify;padding-top:18mm;font-size:11.5pt}
.intro h2{text-align:center}
.toc h2{text-align:center;color:#0b3d31;font-size:17pt}
.toc ol{list-style:none;padding:0;margin:0}
.toc li{margin:0 0 2.4mm}
.toc a{color:#1d1a14;text-decoration:none}
.toc a::after{content:leader('.') target-counter(attr(href),page,arabic-indic);color:#8b6a1e}
.toc .au{display:block;font-size:9pt;color:#7a6a48}
h2.ch{string-set:bt content();page-break-before:always;text-align:center;font-size:17pt;color:#0b3d31;margin:4mm 0 1mm;bookmark-level:1}
.chm{text-align:center;font-size:9.5pt;color:#7a6a48;margin:0 0 2mm}
.chm .ref{direction:ltr;unicode-bidi:isolate}
.sep{text-align:center;color:#b8862b;margin:1mm 0 5mm}
h3{font-size:12.5pt;color:#7a4f0f;margin:5mm 0 2mm;bookmark-level:2;page-break-after:avoid}
p{margin:0 0 2.2mm;text-align:justify;orphans:2;widows:2}
.src h2{text-align:center;color:#0b3d31;font-size:17pt;string-set:bt "المصادر"}
.src table{width:100%;border-collapse:collapse;font-size:9.5pt}
.src td,.src th{border-bottom:.4pt solid #e2d3a8;padding:1.6mm 1mm;vertical-align:top;text-align:right}
.src th{color:#7a4f0f}
.src .ref{direction:ltr;unicode-bidi:isolate;font-size:8.5pt;color:#6b5d3e}
.back{page:back;break-before:page;color:#e9d29a;text-align:center}
.back .emb{margin:0 auto 5mm;padding-top:80mm}
.back p{text-align:center;margin:0}
"""

def parts_of(book):
    """يقسم المصادر إلى أجزاء إن كان الكتاب كبيراً."""
    secs = []
    for s in book['src']:
        n = sum(len(x[1]) for x in s['p'])
        if n / CH_PER_PAGE > PART_PAGES * 1.2:      # مصدر ضخم: يُقطَّع
            chunk, size, i = [], 0, 1
            for x in s['p']:
                chunk.append(x); size += len(x[1])
                if size / CH_PER_PAGE >= PART_PAGES:
                    secs.append(dict(s, p=chunk, cont=i)); chunk, size, i = [], 0, i + 1
            if chunk: secs.append(dict(s, p=chunk, cont=i))
        else:
            secs.append(s)
    out, cur, size = [], [], 0
    for s in secs:
        n = sum(len(x[1]) for x in s['p']) / CH_PER_PAGE
        if cur and size + n > PART_PAGES:
            out.append(cur); cur, size = [], 0
        cur.append(s); size += n
    if cur: out.append(cur)
    return out

def build(book, srcs, part, nparts, hd, gd):
    T = book['t']
    ptxt = f'الجزء {ORD[part]}' if nparts > 1 else ''
    H = [f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{esc(T)}{(" — " + ptxt) if ptxt else ""}</title>'
         f'<meta name="author" content="{DESIGNER}"><style>{CSS.replace("FONTDIR", "file://" + HERE)}</style></head><body>']
    kind = 'قصة' if book['k'].startswith('p-') else 'سيرة السيدة' if book['k'].startswith('m-') else 'سيرة'
    H.append(f'<section class="cover"><div class="f1"></div><div class="f2"></div><div class="emb">{emb(36)}</div>'
             f'<p class="lib">مكتبة السيرة · تطبيق {APP}</p><h1>{esc(kind)} {esc(T)}</h1>'
             f'<p class="sub">{esc(book.get("sub", ""))}</p>' + (f'<div class="part">{ptxt} من {ar(nparts)}</div>' if ptxt else '') +
             f'<div class="orn">❖ ✦ ❖</div><div class="meta">إعداد وتصميم: <b>{DESIGNER}</b><br>تاريخ التصميم: {hd}{" — " if hd else ""}{gd}</div></section>')
    H.append(f'<section class="plain ded"><h2>الإهداء</h2>{DEDICATION}<div class="orn2">✦ ✦ ✦</div></section>')
    if part == 0:
        books = []
        for s in book['src']:
            if s['t'] not in books: books.append(s['t'])
        H.append('<section class="plain intro"><h2>كلمة بين يدي الكتاب</h2>'
                 f'<p>بسم الله الرحمن الرحيم، والحمد لله ربّ العالمين، وصلّى الله على محمد وآله الطاهرين.</p>'
                 f'<p>يجمع هذا الكتاب ما ورد في {esc(kind)} {esc(T)} من الولادة إلى الوفاة، منقولاً بنصّه من {ar(len(books))} من الكتب المعتمدة، '
                 'ومرتّباً بحسب تقدّم مؤلفيها زمناً. ولم نُضِف إلى النصوص شيئاً من عندنا، وذكرنا في رأس كل فصل اسم الكتاب ومؤلفه والجزء والصفحات، '
                 'وجمعنا المصادر كلها في آخر الكتاب ليرجع إليها القارئ.</p>'
                 '<p>والروايات منقولة كما هي في مصادرها، وفيها الصحيح وغيره بحسب أسانيدها؛ والمرجع في الأحكام الشرعية رسائل المراجع العظام.</p>'
                 f'<p>نسأل الله أن ينفع به، وأن يجعله خالصاً لوجهه الكريم.</p><div class="orn2">✦</div><p style="text-align:center">{DESIGNER}</p></section>')
    H.append('<section class="plain toc"><h2>الفهرس</h2><ol>')
    for i, s in enumerate(srcs):
        cont = f' (تتمة {ar(s["cont"])})' if s.get('cont', 1) > 1 else ''
        H.append(f'<li><a href="#c{i}">{esc(s["t"])}{cont}</a><span class="au">{esc(s.get("au", ""))} ({esc(s.get("d", ""))})</span></li>')
    H.append('<li><a href="#srcs">المصادر</a></li></ol></section>')
    for i, s in enumerate(srcs):
        cont = f' (تتمة {ar(s["cont"])})' if s.get('cont', 1) > 1 else ''
        H.append(f'<h2 class="ch" id="c{i}">{esc(s["t"])}{cont}</h2><p class="chm">{esc(s.get("au", ""))} ({esc(s.get("d", ""))}) · <span class="ref">{escl(s.get("ref", ""))}</span></p><div class="sep">❖</div>')
        for k, l in s['p']:
            if k == 'h': H.append(f'<h3>{esc(l)}</h3>')
            else: H.append(f'<p>{esc(l)}</p>')
    H.append('<section class="src" id="srcs" style="page-break-before:always"><h2>المصادر</h2><table><tr><th>الكتاب</th><th>المؤلف</th><th>الموضع</th></tr>')
    seen = set()
    for s in book['src']:
        key = (s['t'], s.get('ref'))
        if key in seen: continue
        seen.add(key)
        H.append(f'<tr><td>{esc(s["t"])}</td><td>{esc(s.get("au", ""))}<br><small>{esc(s.get("d", ""))}</small></td><td class="ref">{escl(s.get("ref", ""))}</td></tr>')
    H.append('</table><p style="margin-top:5mm;font-size:9pt;color:#6b5d3e">النصوص منقولة من مكتبة مدرسة الفقاهة الرقمية (lib.eshia.ir) بحسب الطبعات المعتمدة فيها.</p></section>')
    H.append(f'<section class="back"><div class="emb">{emb(20)}</div><p style="font-size:15pt;color:#f6dc94">{APP}</p>'
             f'<p style="font-size:9.5pt">رفيقك في العبادة والذكر</p><p style="font-size:8.5pt;margin-top:4mm;direction:ltr">{SITE}</p></section></body></html>')
    return ''.join(H)

def main():
    idx = json.load(open(os.path.join(SIRA, 'index.json'), encoding='utf-8'))
    hd, gd = dates()
    man_path = os.path.join(OUT, 'pdf-%s.json' % os.environ.get('SHARD', '0'))
    man = {}
    NS, SH = int(os.environ.get('NSHARD', '1')), int(os.environ.get('SHARD', '0'))
    for n, it in enumerate(idx['items']):
        k = it['k']
        if ONLY and k not in ONLY: continue
        if n % NS != SH: continue
        book = json.load(open(os.path.join(SIRA, k + '.json'), encoding='utf-8'))
        book.setdefault('sub', it.get('sub', ''))
        P = parts_of(book)
        files = []
        for i, srcs in enumerate(P):
            name = f'{k}.pdf' if len(P) == 1 else f'{k}-{i+1}.pdf'
            doc = HTML(string=build(book, srcs, i, len(P), hd, gd), base_url=HERE).render()
            doc.write_pdf(os.path.join(OUT, name))
            files.append({'f': name, 'n': len(doc.pages), 'mb': round(os.path.getsize(os.path.join(OUT, name)) / 1048576, 1)})
            print(k, name, len(doc.pages), 'صفحة', flush=True)
        man[k] = {'v': it.get('v'), 'files': files}
    json.dump(man, open(man_path, 'w', encoding='utf-8'), ensure_ascii=False)

if __name__ == '__main__':
    main()
