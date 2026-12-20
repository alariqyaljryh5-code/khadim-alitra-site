// يجهّز نسخة الحاسوب من صفحة التطبيق نفسها مع تعديل نصوص الأذان
const fs = require('fs'), path = require('path');
let h = fs.readFileSync(path.join(__dirname, '..', 'app', 'index.html'), 'utf8');
const rep = (a, b) => { if (!h.includes(a)) throw new Error('missing: ' + a.slice(0, 40)); h = h.split(a).join(b); };
rep('يُرفع الأذان ما دام التطبيق مفتوحاً على الشاشة؛ فإن كان مغلقاً أو الهاتف مقفلاً فلن يُسمع. وقد يطلب المتصفح لمسة منك قبل التشغيل أول مرة. (في نسخة أندرويد يعمل الأذان والتطبيق مغلق.)',
    'في نسخة الحاسوب يبقى التطبيق يعمل بجوار الساعة بعد إغلاق نافذته، فيُرفع الأذان في وقته ويظهر إشعار. لإيقافه تماماً اختر «خروج» من أيقونته بجوار الساعة.');
rep('في نسخة المتصفح يعمل الأذان ما دامت الصفحة مفتوحة فقط.',
    'في نسخة الحاسوب يعمل الأذان بعد إغلاق النافذة ما دام التطبيق بجوار الساعة، ويبدأ تلقائياً مع تشغيل الحاسوب.');
rep('في المتصفح والحاسوب يعمل المنبّه ما دام التطبيق مفتوحاً. للمنبّه والتطبيق مغلق استعمل نسخة أندرويد أو الآيفون.',
    'في نسخة الحاسوب يرنّ المنبّه ما دام التطبيق بجوار الساعة، حتى بعد إغلاق نافذته، وتظهر النافذة في المقدّمة حين يرنّ.');
fs.mkdirSync(path.join(__dirname, 'app'), { recursive: true });
fs.writeFileSync(path.join(__dirname, 'app', 'index.html'), h);
const src = path.join(__dirname, '..', 'app', 'adhan'), dst = path.join(__dirname, 'app', 'adhan');
if (fs.existsSync(src)) { fs.mkdirSync(dst, { recursive: true }); for (const f of fs.readdirSync(src)) fs.copyFileSync(path.join(src, f), path.join(dst, f)); }
const bsrc = path.join(__dirname, '..', 'app', 'book'), bdst = path.join(__dirname, 'app', 'book');
if (fs.existsSync(bsrc)) fs.cpSync(bsrc, bdst, { recursive: true });
console.log('app/index.html ready', h.length);
const msrc = path.join(__dirname, '..', 'app', 'mafatih.js');
if (fs.existsSync(msrc)) fs.copyFileSync(msrc, path.join(__dirname, 'app', 'mafatih.js'));
fs.cpSync(path.join(__dirname, '..', 'app', 'kids'), path.join(__dirname, 'app', 'kids'), { recursive: true });
fs.copyFileSync(path.join(__dirname, '..', 'app', 'kids.js'), path.join(__dirname, 'app', 'kids.js'));
fs.cpSync(path.join(__dirname, '..', 'app', 'qsd'), path.join(__dirname, 'app', 'qsd'), { recursive: true });
fs.copyFileSync(path.join(__dirname, '..', 'app', 'qasaid.js'), path.join(__dirname, 'app', 'qasaid.js'));
fs.cpSync(path.join(__dirname, '..', 'app', 'alarm'), path.join(__dirname, 'app', 'alarm'), { recursive: true });
fs.cpSync(path.join(__dirname, '..', 'app', 'ai'), path.join(__dirname, 'app', 'ai'), { recursive: true });
for (const f of ['nahj.js', 'sahifa.js', 'hikam.js', 'ahadith.js', 'news.js', 'asma.js']) { const s2 = path.join(__dirname, '..', 'app', f); if (fs.existsSync(s2)) fs.copyFileSync(s2, path.join(__dirname, 'app', f)); }
