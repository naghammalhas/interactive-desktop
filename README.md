# Interactive Desktop · سطح مكتب تفاعلي

A skill for Claude Code that turns the Windows desktop into a living world you can touch.

![A tour of the worlds](docs/tour.gif)

![The seven worlds and the diary](docs/worlds.jpg)

**[العربية بالأسفل](#بالعربية)**

## Install

**The easy way.** Open Claude Code and paste this:

> Install this skill into my skills folder, then set up the interactive desktop: https://github.com/naghammalhas/interactive-desktop

It asks which world, which language and which tools you want, and does the rest.

**By hand.** With [Git](https://git-scm.com), in PowerShell:

```powershell
git clone --depth 1 https://github.com/naghammalhas/interactive-desktop "$env:USERPROFILE\.claude\skills\interactive-desktop"
```

Without Git: press **Code → Download ZIP** at the top of this page, unzip it, and put the folder at `%USERPROFILE%\.claude\skills\interactive-desktop`, so that `SKILL.md` is directly inside it.

Then open a new Claude Code session and say **"Install the interactive desktop."**

**Without Claude Code**, one command does the same with the usual choices:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\interactive-desktop\scripts\interactive-desktop.ps1" install -World toys -Lang en
```

You need 64-bit Windows 10 or 11 and Microsoft WebView2, which most PCs already have. No admin rights are needed.

## The worlds

| World | What is alive in it |
|---|---|
| The Old Neighbourhood | a kite on your pointer, laundry, a cat, sparrows, a ball to kick |
| The Rooftop | stars that join up, fireflies in a jar, a lantern |
| The Poppy Meadow | poppies that bend, dandelions to blow, butterflies, a cat on a swing |
| The Sea | nobody there: deep blue water, the real sound of its waves, a blue glow in them at night, and sand to write on until a wave takes the words |
| The Toy Room | toys with moods, friendships and plans of their own, who decide what to do and talk about it, in 3D, pixel or cartoon style |
| The Desk by the Window | rain, a radio, cassettes, a notebook, a cup of tea |
| The Crayon Book | a child's drawing that came alive, and you can draw on it |

![Pixel and cartoon looks](docs/looks.jpg)

The light follows the real time of day. A clock, tasks, a timer and a note live inside each world. Play a song, from the radio or from any program, and the toys dance to its beat: each on its own first, then hand in hand in a dabke row. The drawn family and the cats join in. Two arrows take you from world to world, or let it bring a new one every day.

**The diary.** Write how the day felt on a sheet of paper. The words fly into the notebook under today's date, and the sheet is blank again. At the end of the year, turn the pages day by day or see the whole year in colours. The notebook opens with a code you choose. The code keeps guests out on the screen; the file on your computer is not encrypted.

## What it does to your computer

- Builds a small program from the code in `host/`, using the compiler that comes with Windows, into `%USERPROFILE%\.interactive-desktop`.
- Hides the Windows desktop icons while it runs and shows small matching ones that open the same things. Your files are never moved, renamed or deleted, and your wallpaper is not changed.
- Has a radio with no songs in it: it plays the audio files in your own Music folder, where they stay. One button opens Fairuz on YouTube in your browser; nothing is opened until you press it.
- Sends nothing anywhere. Sound is only measured for loudness, never recorded. What you write on the sand is not saved.
- Does not start with Windows unless you ask for it.
- Pauses when windows cover the desktop. Measured on one laptop with built-in Intel Iris Xe graphics at 1920×1080: about 11% processor and 43 to 54% graphics while the desktop is in view (measured before the sea was redrawn, so that world may differ), close to nothing while it is covered, and about 500 MB of memory. On battery, that shortens the time you get.

Because the program is built on your computer, it is not signed, and antivirus software may ask about it. Allow it only if you are comfortable with that; the code is all here to read.

## Change, stop, remove

Use the buttons at the bottom of the desktop, the icon beside the clock, or tell Claude: "change the world", "stop the interactive desktop", "remove it".

## Tell me what you think

Did it work on your computer? Which world did you keep? Write it in [Issues](https://github.com/naghammalhas/interactive-desktop/issues), and say which Windows and graphics you have if something went wrong. If you like it, a star helps other people find it.

It has been tried on one Windows 10 laptop so far, so reports from Windows 11 are especially useful.

## بالعربية

سكيل لكلاود كود تحوّل سطح مكتب ويندوز إلى عالم حيّ يتفاعل معك.

**التثبيت**

افتح كلاود كود والصق هذا:

> ثبّت هذه السكيل في مجلد السكيلز، ثم شغّل سطح المكتب التفاعلي: https://github.com/naghammalhas/interactive-desktop

يسألك أي عالم وأي لغة وأي أدوات تريد، ثم يكمل الباقي.

**يدوياً:** اضغط **Code ثم Download ZIP** أعلى الصفحة، وفكّ الضغط، وضع المجلد في `%USERPROFILE%\.claude\skills\interactive-desktop` بحيث يكون ملف `SKILL.md` بداخله مباشرة. ثم افتح جلسة جديدة في كلاود كود واكتب: **«ثبّت سطح المكتب التفاعلي»**.

تحتاج إلى ويندوز 10 أو 11 (64 بت) وبرنامج Microsoft WebView2، وهو موجود على معظم الأجهزة. لا حاجة إلى صلاحيات المسؤول.

**العوالم:** حارة العصر، سطح الدار، مرج شقائق النعمان، البحر، غرفة الألعاب (مجسّمة أو بكسل أو كرتون)، مكتب الشباب، دفتر الرسم. الإضاءة تتبع وقت اليوم الحقيقي، وفي كل عالم ساعة ومهام ومؤقّت وملاحظة. سهمان للتنقّل بين العوالم، أو عالم جديد كل يوم.

**اليوميات:** اكتب على الورقة ما حدث اليوم وكيف كان شعورك، فيطير الكلام إلى الدفتر تحت تاريخ اليوم وتعود الورقة بيضاء. وفي آخر السنة تقلّب الصفحات يوماً بيوم، أو ترى السنة كلها بالألوان. يُفتح الدفتر برمز تختاره. الرمز يمنع الضيف من فتح الدفتر على الشاشة، لكن الملف نفسه على جهازك غير مشفّر.

**البحر:** مكان هادئ بلا شخصيات ولا بيوت. صوته تسجيل حقيقي، وموجه يضيء بالأزرق في الليل. اكتب ما في نفسك على الرمل فتأخذه الموجة، ولا يُحفظ في أي مكان.

**الراديو والرقص:** الراديو يشغّل الأغاني الموجودة في مجلد الموسيقى عندك، ولا توجد أغانٍ داخل السكيل. وعندما تعمل أي أغنية، من الراديو أو من أي برنامج، ترقص الألعاب على إيقاعها ثم تصطفّ للدبكة.

**ماذا يفعل بجهازك؟**

- يبني برنامجاً صغيراً من الشيفرة الموجودة في `host/` ويضعه في `%USERPROFILE%\.interactive-desktop`.
- يخفي أيقونات سطح المكتب أثناء عمله ويعرض بدلها أيقونات صغيرة تفتح الأشياء نفسها. لا ينقل أي ملف ولا يغيّر اسمه ولا يحذفه، ولا يغيّر الخلفية.
- لا يرسل أي شيء إلى أي مكان، ولا يسجّل الصوت؛ يقيس شدّته فقط.
- يتوقّف مؤقتاً عندما تغطّي النوافذ سطح المكتب. وعندما يكون ظاهراً يستهلك من البطارية أكثر من الخلفية العادية.
- لا يعمل تلقائياً مع تشغيل ويندوز إلا إذا طلبت ذلك.

لأن البرنامج يُبنى على جهازك فهو غير موقّع، وقد يسألك برنامج الحماية عنه. اسمح به فقط إذا كنت مطمئناً إليه، والشيفرة كلها هنا للقراءة.

**التغيير والإيقاف والإزالة:** من الأزرار أسفل سطح المكتب، أو من الأيقونة بجانب الساعة، أو قل لكلاود: «غيّر العالم»، «وقّف سطح المكتب التفاعلي»، «احذفه».

**رأيك يهمّني:** هل عمل على جهازك؟ وأي عالم اخترت؟ اكتب ذلك في [Issues](https://github.com/naghammalhas/interactive-desktop/issues). وإذا أعجبك، فالنجمة تساعد غيرك على الوصول إليه. جُرّب حتى الآن على لابتوب واحد بويندوز 10، فتجارب ويندوز 11 مفيدة جداً.

## Licence

MIT. Third-party parts are listed in [THIRD-PARTY.md](THIRD-PARTY.md).
