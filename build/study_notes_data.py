"""Hand-written study notes. Imported by study_notes.py.

Each example is a sentence a learner could meet. Pinyin is filled in from the
HSK readings, so the tones are not typed by hand except where a particle or a
second reading needs an explicit line.
"""

NOTES = {}


def add(hanzi, usage, tokens, en, end="。", gloss=""):
    NOTES[hanzi] = {
        "usage": usage,
        "tokens": list(tokens),
        "en": en,
        "end": end,
        "gloss": gloss,
    }


def raw(hanzi, usage, example, pinyin, en, gloss=""):
    NOTES[hanzi] = {
        "usage": usage,
        "example": example,
        "examplePinyin": pinyin,
        "exampleEn": en,
        "gloss": gloss,
    }


# --- HSK 1 ---

add("一", "一 before a measure word counts things: 一个人, 一天. Before a fourth tone it is pronounced yí.", ["我", "有", "一", "个", "朋友"], "I have one friend.")
add("下雨", "下雨 is the verb for rain. 在下雨 means it is raining now.", ["今天", "在", "下雨"], "It's raining today.")
add("不", "不 goes before a verb or adjective: 不去, 不好. For 有, say 没有.", ["我", "不", "去"], "I'm not going.")
add("中国", "中国 is the country. 在中国 means in China, and 中国人 means Chinese.", ["我", "住", "在", "中国"], "I live in China.")
add("九", "九 is nine. It comes before a measure word: 九个人, 九月.", ["我们", "有", "九", "个", "朋友"], "We have nine friends.")
add("买", "买 takes the thing you buy as its object: 买茶, 买书.", ["我", "想", "买", "茶"], "I want to buy tea.")
add("了", "了 after a verb marks a completed action. It is not the verb “to finish”.", ["我", "吃", "了"], "I've eaten.")
add("五", "五 is five. School talk uses 五个人 and 五月.", ["他", "有", "五", "个", "朋友"], "He has five friends.")
add("人", "人 is a person. Count people with 个: 一个人, 中国人.", ["他", "是", "中国", "人"], "He is Chinese.")
add("什么", "什么 asks “what” and stays before the noun: 什么人, 你吃什么.", ["你", "吃", "什么"], "What are you eating?", end="？")
add("今天", "今天 is a time word. It usually comes before the verb: 今天我去.", ["今天", "我", "去", "工作"], "I'm going to work today.")
add("他", "他 is he or him. 她 is she, and 它 is it. They are all pronounced tā.", ["他", "是", "我", "的", "朋友"], "He is my friend.")
add("会", "会 means a learned skill (我会写) or a prediction (会下雨).", ["我", "会", "写"], "I can write.")
add("住", "住 takes a place with 在: 住在中国, 住在家.", ["我", "住", "在", "家"], "I live at home.")
add("你", "你 is you for friends and peers. Use 您 when you need to be polite.", ["你", "是", "老师", "吗"], "Are you a teacher?", end="？")
add("做", "做 means to make or to do. 做什么 asks what someone is doing.", ["你", "在", "做", "什么"], "What are you doing?", end="？")
add("先生", "先生 follows a surname: 李先生. It is also a polite “sir”.", ["他", "是", "李", "先生"], "He is Mr. Li.")
add("写", "写 takes what you write: 写字, 写名字.", ["我", "写", "我", "的", "名字"], "I'm writing my name.")
add("几", "几 asks a small number: 几个人, 几点. 多少 is for larger amounts.", ["你", "有", "几", "个", "朋友"], "How many friends do you have?", end="？")
add("去", "去 is to go away from the speaker. The place follows: 去中国, 去学校.", ["我", "去", "学校"], "I'm going to school.")
add("吃", "吃 takes food as its object. Drinks use 喝, not 吃.", ["你", "吃", "了", "吗"], "Have you eaten?", end="？")
add("名字", "名字 is a person's name. The usual question is 你叫什么名字.", ["他", "的", "名字", "是", "李"], "His name is Li.")
add("吗", "吗 turns a statement into a yes-no question. It does not mean “what”.", ["你", "是", "老师", "吗"], "Are you a teacher?", end="？")
add("听", "听 takes the person or the sound: 听老师, 听音乐.", ["我", "听", "老师", "说"], "I listen to the teacher.")
add("和", "和 joins nouns: 我和你. It does not join two clauses.", ["我", "和", "你", "去"], "You and I are going.")
add("喝", "喝 is for drinks: 喝茶, 喝水. Food uses 吃.", ["我", "想", "喝", "茶"], "I'd like some tea.")
add("四", "四 is four. Before a measure word: 四个人. 四 is a fourth tone, so 一 before it is yí in 十四.", ["我", "有", "四", "个", "朋友"], "I have four friends.")
add("回", "回 means to go back, or one time. 回家 and 回来 are the everyday uses.", ["我", "回", "家"], "I'm going home.")
add("在", "在 marks a place (在家) or an action in progress (在做).", ["我", "在", "家"], "I'm at home.")
add("坐", "坐 means to sit. 请坐 invites someone to sit. The surname is a different use.", ["请", "坐"], "Please sit down.", gloss="to sit")
add("块", "块 is the measure word for money and for pieces: 一块, 三块钱.", ["这", "是", "一", "块", "钱"], "This is one yuan.", gloss="yuan; piece")
add("家", "家 is home or family. 在家, 回家, and 家人 are the usual patterns.", ["我", "在", "家"], "I'm at home.")
add("工作", "工作 is both the verb “to work” and the noun “a job”.", ["他", "在", "工作"], "He is working.")
add("很", "很 before an adjective is the normal link, as in 很好. It is not always strong “very”.", ["她", "很", "漂亮"], "She is beautiful.")
add("怎么", "怎么 asks “how”, or shows surprise. It sits before the verb.", ["你", "怎么", "去"], "How are you going?", end="？")
add("想", "想 means “want to” before a verb (想去) or “to miss / to think”.", ["我", "想", "去", "中国"], "I want to go to China.")
add("我", "我 is I or me. The plural is 我们.", ["我", "是", "老师"], "I am a teacher.")
add("我们", "我们 is we or us, including the speaker. 咱们 also includes the listener.", ["我们", "是", "朋友"], "We are friends.")
add("是", "是 links two nouns: 他是老师. Adjectives usually take 很, not 是.", ["他", "是", "老师"], "He is a teacher.")
add("月", "月 is a month, or the moon. 一个月, 一月, 三月.", ["我", "住", "了", "一", "个", "月"], "I stayed for a month.")
add("有", "有 means “to have” or “there is”. The negative is 没有, not 不有.", ["我", "有", "朋友"], "I have friends.")
add("朋友", "朋友 is a friend. The measure word is 个: 一个朋友.", ["他", "是", "我", "的", "朋友"], "He is my friend.")
add("来", "来 is to come toward the speaker. 去 is to go away.", ["他", "来", "我", "的", "家"], "He is coming to my home.")
add("漂亮", "漂亮 means good-looking. Put 很 or 太 before it: 很漂亮. Don't say 她是漂亮.", ["她", "很", "漂亮"], "She is beautiful.")
add("爸爸", "爸爸 is dad in speech. 父亲 is the formal word.", ["我", "的", "爸爸", "在", "家"], "My dad is at home.")
add("狗", "狗 is a dog. 我家有狗 is the everyday way to say we have a dog.", ["我", "家", "有", "狗"], "We have a dog.")
add("现在", "现在 means now. It usually stands before the verb.", ["我", "现在", "在", "家"], "I'm at home now.")
add("的", "的 links a description to a noun: 我的书, 今天的工作.", ["他", "是", "我", "的", "老师"], "He is my teacher.")
add("老师", "老师 is a teacher, and a form of address after a surname: 王老师.", ["她", "是", "老师"], "She is a teacher.")
add("能", "能 means the situation allows it. 会 is a skill you have learned.", ["我", "能", "来"], "I can come.")
add("茶", "茶 is tea. The verb is 喝: 喝茶.", ["我", "想", "喝", "茶"], "I'd like some tea.")
add("读", "读 is to read or to study. 读书 can mean reading, or going to school.", ["他", "在", "读", "书"], "He is reading.")
add("谁", "谁 asks who. It can be the subject or the object: 谁来, 你是谁.", ["他", "是", "谁"], "Who is he?", end="？")
add("谢谢", "谢谢 thanks someone. 谢谢你 is the full everyday phrase.", ["谢谢", "你"], "Thank you.")
add("那", "那 is that. 这 is this. 那个人, 那是我的.", ["那", "是", "我", "的", "书"], "That is my book.")
add("都", "都 means all and goes before the verb: 我们都去. It does not go before the noun.", ["我们", "都", "是", "老师"], "We are all teachers.")

# --- HSK 2 ---

add("一起", "一起 means together and goes before the verb: 一起去, 一起吃.", ["我们", "一起", "去"], "Let's go together.")
add("为", "为 means for or for the sake of, mostly in writing and set phrases. Speech often uses 给.", ["他", "为", "家", "人", "工作"], "He works for his family.")
add("也", "也 means also and goes before the verb: 我也去. It does not go before the noun.", ["我", "也", "去"], "I'm going too.")
add("事情", "事情 is a matter or a piece of business. 有事情 means someone is busy with something.", ["我", "今天", "有", "事情"], "I have something on today.")
add("件", "件 is the measure word for clothes, matters, and gifts: 一件, 这件事.", ["这", "件", "很", "新"], "This one is quite new.", gloss="measure word")
add("但是", "但是 contrasts two clauses. 可是 is a bit more spoken.", ["我", "想", "去", "但是", "我", "很", "忙"], "I want to go, but I'm busy.")
add("便宜", "便宜 means inexpensive. 很便宜, 太便宜. The opposite is 贵.", ["这", "件", "很", "便宜"], "This one is cheap.")
add("再", "再 means again, for something that will happen. 又 is for something that happened again.", ["请", "你", "再", "说"], "Please say it again.")
add("准备", "准备 is to get ready. 准备好了 means the preparation is done.", ["我们", "在", "准备"], "We are getting ready.")
add("别", "别 before a verb means don't: 别去, 别说. It is the spoken negative command.", ["别", "去"], "Don't go.")
add("可以", "可以 asks or gives permission: 可以吗, 可以进. 能 is about ability.", ["我", "可以", "去", "吗"], "May I go?", end="？")
add("号", "号 after a number is the day of the month or a number label: 三号, 几号.", ["今天", "是", "三", "号"], "Today is the third.", gloss="number; day")
add("向", "向 means toward. 向他说 is “say to him”; 向前 is forward.", ["他", "向", "我", "来"], "He is coming toward me.")
add("吧", "吧 at the end softens a suggestion or a guess: 走吧, 他是老师吧.", ["我们", "走", "吧"], "Let's go.")
add("咖啡", "咖啡 is coffee, a loanword. The verb is 喝.", ["我", "想", "喝", "咖啡"], "I'd like some coffee.")
add("因为", "因为 gives a reason. The result often follows 所以.", ["因为", "今", "天", "很", "冷"], "Because it's cold today.")
add("它", "它 is it, for animals and things. 他 is he, and 她 is she.", ["它", "是", "我", "的", "狗"], "It is my dog.")
add("就", "就 before a verb means right then, or that something is sooner or smaller than expected.", ["我", "现在", "就", "去"], "I'll go right now.")
add("已经", "已经 means the action is already done. 了 often follows the verb.", ["他", "已经", "走", "了"], "He has already left.")
add("开始", "开始 means to start. 开始工作, 从今天开始.", ["我们", "现在", "开始"], "Let's start now.")
raw(
    "得",
    "得 after a verb introduces a complement: 说得很快, 写得很好. It is neutral de here, not dé “to get”.",
    "她说得很好。",
    "Tā shuō de hěn hǎo.",
    "She speaks very well.",
    "verb complement",
)
add("忙", "忙 means busy. 很忙, 不忙. 你忙吗 is a common greeting.", ["你", "今天", "很", "忙", "吗"], "Are you busy today?", end="？")
add("快乐", "快乐 is happy. 生日快乐 and 新年快乐 are the set wishes.", ["祝", "你", "生日", "快乐"], "Happy birthday.")
add("您", "您 is the polite you, for older people, teachers, and customers.", ["您", "是", "老师", "吗"], "Are you the teacher?", end="？")
add("意思", "意思 is a meaning or an intention. 什么意思 asks what something means.", ["这", "个", "字", "的", "意思", "是", "什么"], "What does this character mean?", end="？")
add("慢", "慢 means slow. 很慢, 慢点儿. The opposite is 快.", ["请", "说", "慢", "一", "点"], "Please speak a little slower.")
add("懂", "懂 means to understand. 听懂了 means you understood what you heard.", ["我", "不", "懂"], "I don't understand.")
add("所以", "所以 introduces the result. The reason often comes first with 因为.", ["我", "很", "忙", "所以", "不", "去"], "I'm busy, so I'm not going.")
add("教室", "教室 is a classroom. 在教室里 means in the classroom.", ["老师", "在", "教室"], "The teacher is in the classroom.")
add("新", "新 means new. 很新, 新老师, 新书.", ["这", "是", "新", "书"], "This is a new book.")
add("旅游", "旅游 is to travel for pleasure. 去旅游, 一起旅游.", ["我们", "想", "去", "旅游"], "We want to go travelling.")
add("时间", "时间 is time in the sense of a length or a moment. 有时间 means to have time.", ["我", "现在", "没", "有", "时间"], "I don't have time now.")
add("正在", "正在 stresses that an action is in progress right now.", ["他", "正在", "工作"], "He is working right now.")
add("洗", "洗 means to wash. 洗手, 洗衣服.", ["我", "去", "洗", "手"], "I'm going to wash my hands.")
add("玩", "玩 means to play or to have fun. 玩得很好 uses 得 for the result.", ["我们", "一起", "玩"], "Let's play together.")
add("生日", "生日 is a birthday. 你的生日是几月几号 is the usual question.", ["今天", "是", "我", "的", "生日"], "Today is my birthday.")
add("眼睛", "眼睛 is the eyes. It is usually plural in Chinese with no extra word.", ["她", "的", "眼睛", "很", "大"], "Her eyes are large.")
add("着", "着 (zhe) after a verb shows an action in progress or a state that continues: 看着, 坐着.", ["他", "看", "着", "我"], "He is looking at me.")
add("离", "离 marks distance from a place: 离学校很近. 离开 means to leave.", ["家", "离", "学校", "很", "近"], "Home is close to school.")
add("穿", "穿 is to wear clothes. 穿上 is to put them on. 戴 is for hats, glasses, and watches.", ["她", "穿", "新", "的"], "She is wearing something new.")
raw(
    "累",
    "我很累 uses the fourth tone, lèi, and means tired. lěi, third tone, means to pile up.",
    "我今天很累。",
    "Wǒ jīn tiān hěn lèi.",
    "I'm tired today.",
    "tired",
)
add("给", "给 marks the person who receives something: 给我, 给他一本书.", ["请", "给", "我", "一", "本", "书"], "Please give me a book.")
add("考试", "考试 is a test. 有考试 and 考试很慢 are school talk; 准备考试 means to prepare for one.", ["明天", "有", "考试"], "There is a test tomorrow.")
add("要", "要 means want, need, or a plan: 要去, 要水. 想 is softer than 要.", ["我", "要", "去", "学校"], "I need to go to school.")
add("觉得", "觉得 means to feel or to think. 我觉得 follows with a clause.", ["我", "觉得", "她", "很", "忙"], "I think she is busy.")
add("让", "让 means to let or to make someone do something: 让我看, 让他去.", ["让", "我", "看"], "Let me see.")
add("贵", "贵 means expensive. 太贵了 is what you say in a shop. It is not the name of Guizhou.", ["这", "件", "太", "贵", "了"], "This one is too expensive.", gloss="expensive")
add("走", "走 means to walk or to leave. 走吧 is “let's go”, and 走路 is to go on foot.", ["我们", "走", "吧"], "Let's go.")
add("路", "路 is a road or a route. 这条路, 走路.", ["这", "条", "路", "很", "长"], "This road is long.")
add("踢", "踢 is to kick. 踢足球 is the usual phrase for playing football.", ["他", "在", "踢"], "He is kicking.")
add("运动", "运动 is exercise or a sport. 运动一下 means to get a bit of exercise.", ["我", "想", "去", "运动"], "I want to go and exercise.")
add("还", "还 means still or yet, and goes before the verb: 他还在. It also means in addition.", ["他", "还", "在", "学校"], "He is still at school.")
add("颜色", "颜色 is a colour. 什么颜色 asks which one.", ["你", "想", "要", "什么", "颜色"], "What colour do you want?", end="？")

# A few cards a new practice session can deal before the HSK set comes up.
raw(
    "乔布斯",
    "乔布斯 is the Chinese name of Steve Jobs.",
    "乔布斯创立了苹果公司。",
    "Qiáo Bù sī chuàng lì le Píng guǒ gōng sī.",
    "Steve Jobs founded Apple.",
)
raw(
    "广东人",
    "广东人 is a person from Guangdong. The place is 广东, and 人 makes the person.",
    "他是广东人。",
    "Tā shì Guǎng dōng rén.",
    "He is from Guangdong.",
)
raw(
    "苏格兰",
    "苏格兰 is Scotland.",
    "苏格兰在英国的北部。",
    "Sū gé lán zài Yīng guó de běi bù.",
    "Scotland is in the north of the United Kingdom.",
)
raw(
    "粵菜",
    "粵菜 is Cantonese food. 菜 here means a cuisine, not one dish.",
    "我很喜欢粵菜。",
    "Wǒ hěn xǐ huan Yuè cài.",
    "I really like Cantonese food.",
)
raw(
    "编程",
    "编程 is writing code. 程序员 is a programmer.",
    "她晚上在家编程。",
    "Tā wǎn shang zài jiā biān chéng.",
    "She writes code at home in the evening.",
)
raw(
    "标题",
    "标题 is the title of an article, book, or video. It is the line at the top, not the whole text.",
    "请给这篇文章写一个标题。",
    "Qǐng gěi zhè piān wén zhāng xiě yí gè biāo tí.",
    "Please write a title for this article.",
)
raw(
    "半个世纪",
    "半个世纪 is half a century, about fifty years.",
    "他在这里住了半个世纪。",
    "Tā zài zhè lǐ zhù le bàn gè shì jì.",
    "He has lived here for half a century.",
)
raw(
    "脖子",
    "脖子 is the neck. 脖子疼 means a sore neck.",
    "我的脖子有点疼。",
    "Wǒ de bó zi yǒu diǎn téng.",
    "My neck hurts a bit.",
)
raw(
    "不幸",
    "不幸 means unfortunate. 不幸的是 introduces bad news.",
    "不幸的是，他没赶上火车。",
    "Bú xìng de shì, tā méi gǎn shàng huǒ chē.",
    "Unfortunately, he missed the train.",
)
raw(
    "芭蕾舞",
    "芭蕾舞 is ballet. 跳芭蕾舞 is to dance ballet.",
    "她从小学习芭蕾舞。",
    "Tā cóng xiǎo xué xí bā lěi wǔ.",
    "She has studied ballet since she was little.",
)
raw(
    "巴黎",
    "巴黎 is Paris.",
    "巴黎是法国的首都。",
    "Bā lí shì Fǎ guó de shǒu dū.",
    "Paris is the capital of France.",
)
raw(
    "比例",
    "比例 is a ratio or a proportion. 成比例 means in proportion.",
    "男女的比例差不多。",
    "Nán nǚ de bǐ lì chà bu duō.",
    "The ratio of men to women is about the same.",
)

from study_notes_rest import register  # noqa: E402

register(add, raw)
