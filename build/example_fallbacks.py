"""Hand-checked example sentences for character cards the corpora miss.

Each entry is a list of (hanzi sentence, English translation). Pinyin is
filled in later. Every sentence must contain the head character.
"""

from __future__ import annotations

# These replace corpus picks when the card needs a clearer everyday set.
CURATED: dict[str, list[tuple[str, str]]] = {
    "缴": [
        ("这个月的电费我已经缴了。", "I have already paid this month's electricity bill."),
        ("请问在哪里缴费？", "Excuse me, where do I pay the fee?"),
        ("你明天记得去缴学费。", "Remember to pay the tuition tomorrow."),
    ],
}

# Gap fill for characters with fewer than two usable corpus sentences.
FALLBACKS: dict[str, list[tuple[str, str]]] = {
    "呗": [
        ("你喜欢就好呗。", "If you like it, that's fine."),
        ("不想去就说呗。", "If you don't want to go, just say so."),
        ("那就这样呗。", "Then let's leave it like that."),
    ],
    "赵": [
        ("我朋友姓赵。", "My friend's surname is Zhao."),
        ("赵老师今天没来。", "Teacher Zhao did not come today."),
        ("请把这份文件交给赵先生。", "Please give this document to Mr. Zhao."),
    ],
    "蒋": [
        ("我同事姓蒋。", "My colleague's surname is Jiang."),
        ("蒋老师在教室里。", "Teacher Jiang is in the classroom."),
        ("请叫蒋小姐来一下。", "Please ask Miss Jiang to come over."),
    ],
    "吕": [
        ("他姓吕，是我的邻居。", "His surname is Lü; he is my neighbor."),
        ("吕老师教我们汉语。", "Teacher Lü teaches us Chinese."),
        ("请把票给吕先生。", "Please give the ticket to Mr. Lü."),
    ],
    "袁": [
        ("我同学姓袁。", "My classmate's surname is Yuan."),
        ("袁老师今天请假了。", "Teacher Yuan took leave today."),
        ("请告诉袁先生会议改时间了。", "Please tell Mr. Yuan the meeting time has changed."),
    ],
    "惟": [
        ("他惟一的爱好是读书。", "His only hobby is reading."),
        ("惟有努力才能进步。", "Only by working hard can you improve."),
        ("这件事惟他知道。", "Only he knows about this matter."),
    ],
    "鸿": [
        ("湖上飞过一只鸿雁。", "A wild goose flew over the lake."),
        ("秋天到了，鸿雁往南飞。", "Autumn has come, and the wild geese are flying south."),
        ("远处有几只鸿雁落在水边。", "A few wild geese landed by the water in the distance."),
    ],
    "卿": [
        ("这位卿士在朝中很有名。", "This high official was well known at court."),
        ("皇帝召见了几位卿大夫。", "The emperor summoned several high officials."),
        ("故事里的卿士说话很客气。", "The high official in the story speaks very politely."),
    ],
    "尉": [
        ("他姓尉，在学校工作。", "His surname is Wei; he works at a school."),
        ("尉老师今天来得很早。", "Teacher Wei came very early today."),
        ("请把名单交给尉先生。", "Please give the list to Mr. Wei."),
    ],
    "甫": [
        ("他年甫二十就开始工作。", "He started working when he was just twenty."),
        ("会议甫一开始，他就发言了。", "As soon as the meeting began, he spoke."),
        ("请问您的台甫是什么？", "May I ask what your courtesy name is?"),
    ],
    "陕": [
        ("他老家在陕西。", "His hometown is in Shaanxi."),
        ("我们坐火车去西安，那是陕西的省会。", "We took the train to Xi'an, the capital of Shaanxi."),
        ("陕西的面食很有名。", "Shaanxi noodle dishes are very famous."),
    ],
    "怔": [
        ("听到这个消息，她怔住了。", "When she heard the news, she froze in shock."),
        ("他怔怔地看着窗外。", "He stared out the window in a daze."),
        ("孩子怔了一下，然后笑了。", "The child froze for a moment, then smiled."),
    ],
    "蔡": [
        ("我朋友姓蔡。", "My friend's surname is Cai."),
        ("蔡老师明天有课。", "Teacher Cai has class tomorrow."),
        ("请把雨伞还给蔡小姐。", "Please return the umbrella to Miss Cai."),
    ],
    "淮": [
        ("淮河从这座城市旁边流过。", "The Huai River flows past this city."),
        ("他们坐船过了淮河。", "They crossed the Huai River by boat."),
        ("淮北的冬天比较冷。", "Winters in Huaibei are rather cold."),
    ],
    "猿": [
        ("动物园里有几只猿。", "There are several apes in the zoo."),
        ("这只猿会用石头敲开坚果。", "This ape can crack nuts with a stone."),
        ("孩子们安静地看着猿爬树。", "The children quietly watched the ape climb a tree."),
    ],
    "禄": [
        ("他希望家人平安，也希望生活有福禄。", "He hopes his family stays safe and that life brings good fortune."),
        ("古代官员靠俸禄生活。", "Officials in former times lived on their official salary."),
        ("老人常说平安就是福禄。", "Older people often say that safety itself is good fortune."),
    ],
    "轩": [
        ("他姓轩，刚搬到这里。", "His surname is Xuan; he just moved here."),
        ("轩老师说话很温和。", "Teacher Xuan speaks very gently."),
        ("请把椅子借给轩先生。", "Please lend the chair to Mr. Xuan."),
    ],
    "彪": [
        ("他姓彪，是新来的同事。", "His surname is Biao; he is a new colleague."),
        ("彪老师下午有空。", "Teacher Biao is free this afternoon."),
        ("请告诉彪先生门已经开了。", "Please tell Mr. Biao the door is already open."),
    ],
    "斌": [
        ("他的名字叫文斌。", "His name is Wenbin."),
        ("老师在黑板上写了一个斌字。", "The teacher wrote the character bin on the blackboard."),
        ("她给儿子取名斌。", "She named her son Bin."),
    ],
    "棠": [
        ("院子里有一棵海棠。", "There is a crabapple tree in the courtyard."),
        ("春天海棠花开了。", "In spring the crabapple blossoms opened."),
        ("她买了一束海棠花。", "She bought a bunch of crabapple flowers."),
    ],
    "靖": [
        ("他姓靖，在银行上班。", "His surname is Jing; he works at a bank."),
        ("靖老师把作业收走了。", "Teacher Jing collected the homework."),
        ("请叫靖先生接电话。", "Please ask Mr. Jing to take the call."),
    ],
    "汝": [
        ("汝可先坐下休息。", "You may sit down and rest first."),
        ("古书里常用汝来称呼对方。", "Old books often use ru to address the other person."),
        ("老师笑着说：汝今日来得早。", "The teacher said with a smile: You came early today."),
    ],
    "娟": [
        ("她的字很娟秀。", "Her handwriting is graceful."),
        ("这个名字里的娟有秀美的意思。", "The juan in this name means graceful and pretty."),
        ("她写了一行娟秀的小字。", "She wrote a line of graceful small characters."),
    ],
    "寇": [
        ("村里的人一起赶走了贼寇。", "The villagers drove the bandits away together."),
        ("故事里海盗是一群海寇。", "In the story the pirates are a band of sea raiders."),
        ("夜里要小心盗寇。", "At night one must watch out for robbers."),
    ],
    "妃": [
        ("故事里的妃子住在宫里。", "The consort in the story lived in the palace."),
        ("皇帝身边有一位妃子。", "There was a consort beside the emperor."),
        ("这出戏讲的是一位妃子的生活。", "This play is about a consort's life."),
    ],
    "剿": [
        ("警察正在剿灭这个犯罪团伙。", "The police are wiping out this criminal gang."),
        ("他们决定进山剿匪。", "They decided to go into the mountains to suppress the bandits."),
        ("这次行动的目标是剿灭剩余的敌人。", "The goal of this operation is to wipe out the remaining enemy."),
    ],
    "蹄": [
        ("马蹄在路上发出声音。", "The horse's hooves made a sound on the road."),
        ("雪地上留下了蹄印。", "Hoofprints were left in the snow."),
        ("这道菜是红烧猪蹄。", "This dish is braised pig's trotters."),
    ],
    "桐": [
        ("路边种着几棵梧桐。", "Several plane trees are planted by the road."),
        ("秋天梧桐叶落了。", "In autumn the plane-tree leaves fell."),
        ("院子里有一棵泡桐。", "There is a paulownia tree in the courtyard."),
    ],
    "沪": [
        ("沪是上海的简称。", "Hu is the short name for Shanghai."),
        ("他坐沪宁线的火车去南京。", "He took the Shanghai–Nanjing train to Nanjing."),
        ("今晚有一场沪剧。", "There is a Shanghai opera performance tonight."),
    ],
    "鳞": [
        ("鱼鳞在阳光下发亮。", "The fish scales shone in the sunlight."),
        ("他小心地刮掉鱼鳞。", "He carefully scraped off the fish scales."),
        ("这种鱼的鳞很小。", "This kind of fish has very small scales."),
    ],
    "愕": [
        ("听到这个消息，大家都惊愕了。", "Everyone was stunned when they heard the news."),
        ("他愕然地看着我。", "He looked at me in astonishment."),
        ("这个结果让她很错愕。", "This result left her quite stunned."),
    ],
    "衙": [
        ("古时候打官司要去衙门。", "In former times people went to the yamen to bring a lawsuit."),
        ("县衙门口站着两个差役。", "Two yamen runners stood at the county office gate."),
        ("他在衙门里当差。", "He worked as a runner in the yamen."),
    ],
    "聂": [
        ("我邻居姓聂。", "My neighbor's surname is Nie."),
        ("聂老师教音乐。", "Teacher Nie teaches music."),
        ("请把票给聂先生。", "Please give the ticket to Mr. Nie."),
    ],
    "鳍": [
        ("鱼鳍帮助鱼在水里转向。", "Fins help a fish turn in the water."),
        ("这条鱼的鳍受伤了。", "This fish's fin is injured."),
        ("鲨鱼的鳍露出了水面。", "The shark's fin broke the surface of the water."),
    ],
    "隋": [
        ("隋朝的时间不长。", "The Sui dynasty did not last long."),
        ("大运河在隋代开凿。", "The Grand Canal was dug in the Sui period."),
        ("博物馆里有隋代的展品。", "The museum has exhibits from the Sui dynasty."),
    ],
    "擒": [
        ("警察很快擒住了小偷。", "The police quickly captured the thief."),
        ("故事里的英雄生擒了敌人。", "The hero in the story captured the enemy alive."),
        ("猫擒住了一只老鼠。", "The cat caught a mouse."),
    ],
    "苑": [
        ("他姓苑，住在城东。", "His surname is Yuan; he lives in the east of the city."),
        ("苑老师下午没有课。", "Teacher Yuan has no class this afternoon."),
        ("请把书还给苑小姐。", "Please return the book to Miss Yuan."),
    ],
    "禹": [
        ("大禹治水的故事很有名。", "The story of Yu the Great taming the floods is famous."),
        ("孩子们在课上听到了禹的故事。", "The children heard the story of Yu in class."),
        ("传说禹花了很多年治理洪水。", "Legend says Yu spent many years controlling the floods."),
    ],
    "乍": [
        ("乍一看，这件衣服像新的。", "At first glance, this piece of clothing looks new."),
        ("天气乍暖还寒。", "The weather has suddenly turned warm, yet it is still chilly."),
        ("他乍一听还不太相信。", "When he first heard it, he did not quite believe it."),
    ],
    "庐": [
        ("山上有一座茅庐。", "There is a thatched hut on the mountain."),
        ("他在庐山住了三天。", "He stayed on Mount Lu for three days."),
        ("那间草庐很小，但是很干净。", "That thatched hut is small but very clean."),
    ],
    "孽": [
        ("他不想再造孽了。", "He does not want to do evil anymore."),
        ("老人们说不要造孽。", "Older people say one should not commit sins."),
        ("故事里的坏人最后受到了惩罚，因为他罪孽深重。", "The villain in the story was punished in the end because his crimes were grave."),
    ],
    "鄂": [
        ("鄂是湖北的简称。", "E is the short name for Hubei."),
        ("他从鄂西来到武汉。", "He came to Wuhan from western Hubei."),
        ("这条铁路连接湘鄂两地。", "This railway connects Hunan and Hubei."),
    ],
    "磷": [
        ("这种肥料含有磷。", "This fertilizer contains phosphorus."),
        ("火柴头上有磷。", "There is phosphorus on the match head."),
        ("植物生长需要氮、磷和钾。", "Plants need nitrogen, phosphorus, and potassium to grow."),
    ],
    "迂": [
        ("他的想法有点迂腐。", "His ideas are a bit pedantic."),
        ("不要把简单的事办得太迂。", "Don't handle a simple matter in too roundabout a way."),
        ("这条路有点迂，但是比较安全。", "This road is a bit roundabout, but it is safer."),
    ],
    "颅": [
        ("医生检查了他的颅骨。", "The doctor examined his skull."),
        ("头盔可以保护头颅。", "A helmet can protect the head."),
        ("他摔倒后颅部有点疼。", "After he fell, his head hurt a little."),
    ],
    "悯": [
        ("她怜悯那只受伤的小鸟。", "She pitied the injured little bird."),
        ("他对穷人很怜悯。", "He feels great pity for poor people."),
        ("听到这个故事，大家都心生怜悯。", "After hearing this story, everyone felt compassion."),
    ],
    "炕": [
        ("北方的屋子里常有炕。", "Houses in the north often have a kang bed-stove."),
        ("冬天一家人坐在炕上吃饭。", "In winter the family sits on the kang to eat."),
        ("奶奶把被子铺在炕上。", "Grandma spread the quilt on the kang."),
    ],
    "宦": [
        ("他年轻时在外宦游多年。", "When he was young he spent many years traveling as an official."),
        ("故事里有一位宦官。", "There is a eunuch in the story."),
        ("这位官员宦途并不顺利。", "This official's career was not smooth."),
    ],
    "踱": [
        ("他在房间里踱来踱去。", "He paced back and forth in the room."),
        ("老人在院子里踱步。", "The old man strolled in the courtyard."),
        ("她一边踱步一边想问题。", "She thought about the problem while pacing."),
    ],
    "熔": [
        ("铁在高温下会熔化。", "Iron melts at a high temperature."),
        ("工人把金属熔成液体。", "The workers melted the metal into liquid."),
        ("蜡烛点燃后慢慢熔了。", "After the candle was lit, it slowly melted."),
    ],
    "庶": [
        ("这件事关系到庶民的生活。", "This matter concerns the lives of ordinary people."),
        ("古代庶民很少有机会读书。", "In former times ordinary people rarely had a chance to study."),
        ("他出身庶族，靠自己努力读书。", "He came from a common family and studied hard on his own."),
    ],
    "庵": [
        ("山上有一座小尼姑庵。", "There is a small nunnery on the mountain."),
        ("那座庵很安静。", "That temple hut is very quiet."),
        ("她走进庵里避雨。", "She went into the hut to take shelter from the rain."),
    ],
    "沁": [
        ("花香沁人心脾。", "The fragrance of the flowers is refreshing."),
        ("雨水沁入泥土。", "The rainwater seeped into the soil."),
        ("凉风沁人，大家都不想进屋。", "The cool breeze was refreshing, and nobody wanted to go inside."),
    ],
    "蝉": [
        ("夏天晚上能听到蝉叫。", "On summer evenings you can hear cicadas singing."),
        ("一只蝉停在树上。", "A cicada rested on the tree."),
        ("孩子们在树下找蝉。", "The children looked for cicadas under the tree."),
    ],
    "鹃": [
        ("春天能听到杜鹃叫。", "In spring you can hear the cuckoo."),
        ("山上开满了杜鹃花。", "The mountain was covered with azalea blossoms."),
        ("她很喜欢杜鹃花。", "She likes azaleas very much."),
    ],
    "皓": [
        ("今晚月色皓洁。", "The moonlight is bright and clear tonight."),
        ("她笑起来露出皓齿。", "When she smiled, her bright teeth showed."),
        ("皓月当空，路上很亮。", "A bright moon hung in the sky, and the road was well lit."),
    ],
    "匣": [
        ("她把项链放进匣子里。", "She put the necklace into the small box."),
        ("桌上有一个木匣。", "There is a wooden box on the table."),
        ("请把印章放回匣子。", "Please put the seal back in the box."),
    ],
    "峨": [
        ("远处的山很高，看起来很巍峨。", "The distant mountain is high and looks towering."),
        ("他们去了峨眉山。", "They went to Mount Emei."),
        ("峨眉山的风景很美。", "The scenery of Mount Emei is beautiful."),
    ],
    "冉": [
        ("太阳冉冉升起。", "The sun rose slowly."),
        ("国旗冉冉上升。", "The national flag rose slowly."),
        ("他姓冉，是新同学。", "His surname is Ran; he is a new classmate."),
    ],
    "赦": [
        ("国王赦免了那个犯人。", "The king pardoned that prisoner."),
        ("他请求得到宽恕和赦免。", "He asked for forgiveness and a pardon."),
        ("法律不会轻易赦免这种行为。", "The law will not lightly pardon this kind of act."),
    ],
    "缎": [
        ("她穿了一件缎子衣服。", "She wore a satin garment."),
        ("这块绸缎很光滑。", "This piece of silk satin is very smooth."),
        ("窗帘是用缎子做的。", "The curtains are made of satin."),
    ],
    "霄": [
        ("烟火冲上云霄。", "The fireworks shot up into the clouds."),
        ("飞机飞入云霄。", "The plane flew up into the sky."),
        ("歌声响彻云霄。", "The singing rang through the skies."),
    ],
    "邑": [
        ("这座小城古时候是一个邑。", "This small town was a yi district in ancient times."),
        ("他从邻邑赶来。", "He hurried over from the neighboring town."),
        ("古书里的邑多指城邑。", "In old books, yi usually means a town."),
    ],
    "忿": [
        ("他心里很忿怒。", "He felt very angry inside."),
        ("听到不公平的话，她十分气忿。", "When she heard the unfair words, she was quite indignant."),
        ("他强忍着忿恨，没有发火。", "He held back his anger and resentment and did not lose his temper."),
    ],
    "锣": [
        ("远处传来敲锣的声音。", "The sound of a gong came from far away."),
        ("开场前先敲了三下锣。", "Before the show began, the gong was struck three times."),
        ("孩子们围着看人打锣。", "The children gathered to watch someone beat the gong."),
    ],
    "犁": [
        ("农民用犁耕地。", "The farmer uses a plow to till the field."),
        ("这头牛会拉犁。", "This ox can pull a plow."),
        ("他把犁放在田边。", "He put the plow at the edge of the field."),
    ],
    "栈": [
        ("山路上有一段栈道。", "There is a plank walkway on the mountain road."),
        ("货物先放在货栈里。", "The goods were stored in the warehouse first."),
        ("他们沿着栈道慢慢走。", "They walked slowly along the plank road."),
    ],
    "褂": [
        ("爷爷穿着一件旧褂子。", "Grandpa is wearing an old Chinese-style jacket."),
        ("他把褂子挂在门后。", "He hung the jacket behind the door."),
        ("这件短褂很凉快。", "This short jacket is nice and cool."),
    ],
    "叽": [
        ("小鸟在树上叽叽喳喳。", "The little birds are chirping in the tree."),
        ("孩子叽叽咕咕地说个不停。", "The child kept muttering without stopping."),
        ("别叽叽歪歪了，快出发。", "Stop grumbling and set off now."),
    ],
    "巍": [
        ("远处有一座巍峨的高山。", "There is a lofty high mountain in the distance."),
        ("那座塔巍然立在城中。", "That tower stands imposingly in the city."),
        ("巍巍青山就在眼前。", "The towering green mountains are right before our eyes."),
    ],
    "戎": [
        ("他姓戎，在医院工作。", "His surname is Rong; he works at a hospital."),
        ("戎老师今天值班。", "Teacher Rong is on duty today."),
        ("请把报纸给戎先生。", "Please give the newspaper to Mr. Rong."),
    ],
    "恃": [
        ("做事不能只恃别人帮忙。", "When doing things, one cannot only rely on others' help."),
        ("他有恃无恐，因为家里有钱。", "He is fearless because he has backing; his family has money."),
        ("孩子恃宠，常常不听话。", "The child, relying on being favored, often does not listen."),
    ],
    "芜": [
        ("院子很久没人打扫，已经荒芜了。", "The courtyard has not been cleaned for a long time and is already overgrown."),
        ("这篇文字有些芜杂。", "This piece of writing is somewhat cluttered."),
        ("田地荒芜，长满了草。", "The fields are neglected and overgrown with grass."),
    ],
    "佃": [
        ("从前许多农民向地主佃田。", "In the past many farmers rented fields from landlords."),
        ("他靠佃耕养活家人。", "He supported his family by tenant farming."),
        ("这块地是佃来的。", "This plot of land is rented."),
    ],
    "皖": [
        ("皖是安徽的简称。", "Wan is the short name for Anhui."),
        ("他从皖南来到合肥。", "He came to Hefei from southern Anhui."),
        ("今晚电视里有皖剧。", "There is Anhui opera on television tonight."),
    ],
    "匕": [
        ("他随身带着一把匕首。", "He carries a dagger with him."),
        ("博物馆里有古代的匕首。", "The museum has ancient daggers."),
        ("请把那把匕首收起来。", "Please put that dagger away."),
    ],
    "尧": [
        ("传说尧是一位贤明的领袖。", "Legend says Yao was a wise leader."),
        ("孩子们听了尧和舜的故事。", "The children heard the stories of Yao and Shun."),
        ("他给儿子取名尧。", "He named his son Yao."),
    ],
    "蕊": [
        ("这朵花的花蕊是黄色的。", "The stamens of this flower are yellow."),
        ("蜜蜂在花蕊上采蜜。", "The bee is gathering nectar from the flower's center."),
        ("她小心地不碰坏花蕊。", "She was careful not to damage the flower's stamens."),
    ],
    "榆": [
        ("路边有一棵老榆树。", "There is an old elm by the road."),
        ("榆树叶在秋天变黄。", "Elm leaves turn yellow in autumn."),
        ("孩子们在榆树下乘凉。", "The children cooled off under the elm tree."),
    ],
    "殉": [
        ("他不愿为这种事殉职。", "He is unwilling to die in the line of duty over such a matter."),
        ("故事里的将军殉国了。", "The general in the story died for his country."),
        ("消防员殉职，大家都很难过。", "The firefighter died on duty, and everyone was deeply saddened."),
    ],
    "桔": [
        ("中药里有一味叫桔梗。", "One herb in Chinese medicine is called platycodon."),
        ("她去药店买桔梗。", "She went to the pharmacy to buy platycodon."),
        ("桔梗的根可以入药。", "The root of platycodon can be used as medicine."),
    ],
    "喳": [
        ("麻雀在窗外喳喳叫。", "Sparrows are chirping outside the window."),
        ("孩子们叽叽喳喳说个不停。", "The children chattered without stopping."),
        ("树上的鸟又喳喳叫起来了。", "The birds in the tree started chirping again."),
    ],
    "霎": [
        ("霎时间，雨停了。", "In an instant, the rain stopped."),
        ("灯霎地一下亮了。", "The light came on in a flash."),
        ("霎霎的小雨下了一夜。", "A light drizzle fell all night."),
    ],
    "窖": [
        ("农民把白菜放进菜窖。", "The farmer put the cabbages into the vegetable cellar."),
        ("这瓶酒在地窖里放了十年。", "This bottle of wine sat in the cellar for ten years."),
        ("冬天他们从窖里取出土豆。", "In winter they took potatoes out of the cellar."),
    ],
    "祠": [
        ("村里有一座祠堂。", "There is an ancestral hall in the village."),
        ("清明时家人去祠堂祭拜。", "At Qingming the family goes to the ancestral hall to pay respects."),
        ("这座神祠已经很旧了。", "This shrine is already very old."),
    ],
    "肋": [
        ("他跑步时肋骨有点疼。", "His ribs hurt a little when he runs."),
        ("医生按了按他的肋骨。", "The doctor pressed on his ribs."),
        ("她双手叉在两肋。", "She put her hands on her hips."),
    ],
    "硅": [
        ("这种材料含有硅。", "This material contains silicon."),
        ("电脑芯片的主要材料是硅。", "The main material of computer chips is silicon."),
        ("沙滩上的沙子里有硅。", "There is silicon in the sand on the beach."),
    ],
    "梧": [
        ("院子里有一棵梧桐。", "There is a Chinese parasol tree in the courtyard."),
        ("梧桐叶落了，秋天到了。", "The parasol-tree leaves have fallen; autumn has come."),
        ("他们坐在梧桐树下聊天。", "They sat under the parasol tree and chatted."),
    ],
    "鸥": [
        ("海边有许多海鸥。", "There are many seagulls by the sea."),
        ("一只鸥鸟落在船上。", "A gull landed on the boat."),
        ("孩子们给海鸥扔面包。", "The children threw bread to the seagulls."),
    ],
    "巳": [
        ("巳时大约是上午九点到十一点。", "The si hour is roughly nine to eleven in the morning."),
        ("他属蛇，也就是巳蛇。", "He was born in the year of the snake, that is, the si snake."),
        ("古书用巳来记时辰。", "Old books use si to mark the hour."),
    ],
    "隅": [
        ("他把箱子放在墙隅。", "He put the box in the corner by the wall."),
        ("屋子的一隅摆着一张小桌。", "A small table stood in one corner of the room."),
        ("她坐在咖啡馆的一隅看书。", "She sat in a corner of the cafe and read."),
    ],
    "檀": [
        ("这串珠子是檀香木做的。", "This string of beads is made of sandalwood."),
        ("盒子打开后有一股檀香。", "When the box was opened, there was a scent of sandalwood."),
        ("他姓檀，刚搬来。", "His surname is Tan; he just moved here."),
    ],
    "寅": [
        ("寅时是凌晨三点到五点。", "The yin hour is three to five in the morning."),
        ("他属虎，也就是寅虎。", "He was born in the year of the tiger, that is, the yin tiger."),
        ("老人早在寅时就起床了。", "The old man got up as early as the yin hour."),
    ],
    "瑙": [
        ("她戴着一串玛瑙项链。", "She is wearing a carnelian necklace."),
        ("这块玛瑙是红色的。", "This piece of agate is red."),
        ("店里卖各种玛瑙。", "The shop sells all kinds of agate."),
    ],
    "毡": [
        ("地上铺着一块毛毡。", "A piece of felt is spread on the floor."),
        ("牧民用毡做帐篷。", "Herders use felt to make tents."),
        ("他把毡帽戴在头上。", "He put the felt hat on his head."),
    ],
    "褥": [
        ("床上铺着厚褥子。", "A thick mattress is spread on the bed."),
        ("她把褥子拿到太阳下晒。", "She took the mattress out to sun it."),
        ("冬天要换一床暖褥。", "In winter one should change to a warm mattress."),
    ],
    "捻": [
        ("她用手指捻着线。", "She twirled the thread with her fingers."),
        ("他把纸捻成一个小卷。", "He twisted the paper into a small roll."),
        ("奶奶一边说话一边捻麻。", "Grandma twisted hemp while she talked."),
    ],
    "圃": [
        ("屋后有一个菜圃。", "There is a vegetable garden behind the house."),
        ("园丁在花圃里浇水。", "The gardener is watering the flower beds."),
        ("孩子们在苗圃里看小树。", "The children looked at the saplings in the nursery."),
    ],
    "钠": [
        ("这种盐含有钠。", "This salt contains sodium."),
        ("医生让他少吃钠。", "The doctor told him to eat less sodium."),
        ("海水里有很多钠。", "There is a lot of sodium in seawater."),
    ],
    "袄": [
        ("冬天她穿上棉袄。", "In winter she puts on a cotton-padded jacket."),
        ("这件袄子有点旧了。", "This padded jacket is a bit old."),
        ("出门前记得穿袄。", "Remember to put on a padded jacket before going out."),
    ],
    "撮": [
        ("他撮起一小撮盐放进汤里。", "He picked up a pinch of salt and put it in the soup."),
        ("她撮了一点茶叶。", "She took a pinch of tea leaves."),
        ("地上有一撮土。", "There is a small pile of dirt on the ground."),
    ],
    "堰": [
        ("河边修了一道堰。", "A weir was built by the river."),
        ("都江堰是有名的水利工程。", "Dujiangyan is a famous water-control project."),
        ("水从堰上慢慢流过去。", "The water flowed slowly over the weir."),
    ],
    "匾": [
        ("门上挂着一块匾。", "A horizontal inscribed board hangs above the door."),
        ("这块牌匾是木头做的。", "This plaque is made of wood."),
        ("店门口的匾写着店名。", "The board at the shop entrance bears the shop name."),
    ],
    "贻": [
        ("他的粗心贻误了工作。", "His carelessness delayed the work."),
        ("不要贻误孩子的学习。", "Do not hold up the child's studies."),
        ("海边能捡到贻贝。", "You can pick up mussels by the sea."),
    ],
    "蠕": [
        ("蚯蚓在土里蠕动。", "The earthworm is wriggling in the soil."),
        ("毛毛虫慢慢蠕动。", "The caterpillar wriggled slowly."),
        ("他看见一条虫在叶子上蠕动。", "He saw a worm wriggling on the leaf."),
    ],
    "撩": [
        ("她撩起窗帘看外面。", "She lifted the curtain to look outside."),
        ("风撩起了她的头发。", "The wind lifted her hair."),
        ("他撩开门帘走了进去。", "He lifted the door curtain and went in."),
    ],
    "锌": [
        ("这种电池含有锌。", "This battery contains zinc."),
        ("医生建议他补充锌。", "The doctor suggested that he take more zinc."),
        ("门上的镀锌层可以防锈。", "The zinc coating on the door can prevent rust."),
    ],
    "滇": [
        ("滇是云南的简称。", "Dian is the short name for Yunnan."),
        ("他们去滇池边散步。", "They went for a walk by Dianchi Lake."),
        ("滇菜又辣又香。", "Yunnan cuisine is spicy and fragrant."),
    ],
    "吆": [
        ("小贩在街上吆喝。", "The vendor is hawking in the street."),
        ("他大声吆喝，让大家让路。", "He shouted loudly for everyone to make way."),
        ("别在楼道里吆喝。", "Don't shout in the stairwell."),
    ],
    "璧": [
        ("博物馆里有一块玉璧。", "There is a jade disc in the museum."),
        ("这块璧是圆形的，中间有孔。", "This bi disc is round and has a hole in the center."),
        ("古人把璧当作贵重的礼物。", "People in ancient times treated the bi disc as a precious gift."),
    ],
    "沥": [
        ("雨水从屋檐滴沥下来。", "Rainwater dripped down from the eaves."),
        ("她把米沥干。", "She drained the rice."),
        ("壶里的水慢慢沥出来。", "The water in the pot slowly strained out."),
    ],
    "粱": [
        ("北方人常吃高粱。", "People in the north often eat sorghum."),
        ("地里种着一片高粱。", "A field of sorghum is growing there."),
        ("这种酒是用高粱做的。", "This liquor is made from sorghum."),
    ],
    "蜕": [
        ("蛇会蜕皮。", "Snakes shed their skin."),
        ("蝉蜕留在树干上。", "The cicada's shed shell stayed on the trunk."),
        ("孩子长大了，像蜕了一层皮。", "The child has grown up, as if he had shed a skin."),
    ],
    "箫": [
        ("他会吹箫。", "He can play the xiao flute."),
        ("远处传来箫声。", "The sound of a xiao came from far away."),
        ("这支箫是竹子做的。", "This xiao is made of bamboo."),
    ],
    "缭": [
        ("山中烟雾缭绕。", "Mist winds around the mountains."),
        ("厨房里蒸汽缭绕。", "Steam swirled around the kitchen."),
        ("她把衣服缭了几针。", "She sewed a few slanting stitches in the clothes."),
    ],
    "渝": [
        ("渝是重庆的简称。", "Yu is the short name for Chongqing."),
        ("成渝铁路连接成都和重庆。", "The Chengdu–Chongqing railway connects the two cities."),
        ("他坐火车去渝北。", "He took the train to Yubei."),
    ],
    "偎": [
        ("孩子偎在妈妈身边。", "The child snuggled beside his mother."),
        ("小猫偎着火炉睡觉。", "The kitten slept curled up by the stove."),
        ("她偎依在他肩上。", "She leaned against his shoulder."),
    ],
    "揩": [
        ("他揩了揩额头上的汗。", "He wiped the sweat from his forehead."),
        ("请把桌子揩干净。", "Please wipe the table clean."),
        ("她用毛巾揩脸。", "She wiped her face with a towel."),
    ],
    "碘": [
        ("伤口上可以涂碘酒。", "You can put iodine on a wound."),
        ("这种盐加了碘。", "This salt has iodine added."),
        ("医生用碘伏给伤口消毒。", "The doctor disinfected the wound with iodophor."),
    ],
    "戊": [
        ("天干的第五位是戊。", "The fifth of the heavenly stems is wu."),
        ("他出生的那年是戊辰年。", "The year he was born was a wuchen year."),
        ("古书用戊来记年。", "Old books use wu to record the year."),
    ],
    "驹": [
        ("草地上有一匹小马驹。", "There is a foal on the grass."),
        ("马驹跟在母马后面。", "The foal followed behind the mare."),
        ("孩子们喜欢看小马驹跑。", "The children like watching the foal run."),
    ],
    "蛤": [
        ("海边能捡到蛤蜊。", "You can pick up clams by the sea."),
        ("今晚我们吃蛤蜊汤。", "Tonight we are having clam soup."),
        ("他把蛤蜊放进篮子里。", "He put the clams into the basket."),
    ],
    "跺": [
        ("他气得直跺脚。", "He was so angry that he kept stamping his feet."),
        ("孩子们在雪地里跺脚取暖。", "The children stamped their feet in the snow to keep warm."),
        ("她跺了跺脚上的泥。", "She stamped the mud off her shoes."),
    ],
    "鬓": [
        ("父亲的鬓角已经白了。", "Father's temples have already turned white."),
        ("她把头发拢到鬓边。", "She gathered her hair toward her temples."),
        ("风吹过他的鬓发。", "The wind blew through the hair at his temples."),
    ],
    "唧": [
        ("他用唧筒抽水。", "He pumped water with a pump."),
        ("小鸟在枝头唧唧叫。", "The little birds chirped on the branch."),
        ("这台唧筒坏了。", "This pump is broken."),
    ],
    "皿": [
        ("实验室里有许多玻璃器皿。", "There are many glass vessels in the laboratory."),
        ("请把这些器皿洗干净。", "Please wash these vessels clean."),
        ("培养皿放在桌子上。", "The petri dish is on the table."),
    ],
    "筏": [
        ("他们坐竹筏过河。", "They crossed the river on a bamboo raft."),
        ("木筏停在岸边。", "The wooden raft is moored by the bank."),
        ("孩子们想坐筏子玩。", "The children want to ride the raft for fun."),
    ],
    "苞": [
        ("枝头有几个花苞。", "There are several flower buds on the branch."),
        ("桃花的花苞还没有开。", "The peach buds have not opened yet."),
        ("雨后花苞更大了。", "After the rain the buds grew larger."),
    ],
    "泵": [
        ("水泵坏了，院子里没有水。", "The water pump is broken, so there is no water in the yard."),
        ("工人修好了水泵。", "The workers repaired the water pump."),
        ("这台泵每分钟能抽很多水。", "This pump can draw a lot of water each minute."),
    ],
    "钾": [
        ("香蕉里含有钾。", "Bananas contain potassium."),
        ("这种肥料含钾。", "This fertilizer contains potassium."),
        ("医生让他多吃含钾的食物。", "The doctor told him to eat more foods that contain potassium."),
    ],
    "蹂": [
        ("请不要践踏和蹂躏草坪。", "Please do not trample and crush the lawn."),
        ("敌军蹂躏了这座村庄。", "The enemy troops ravaged this village."),
        ("游客不能蹂躏花草。", "Visitors must not trample the flowers and plants."),
    ],
    "躏": [
        ("敌军蹂躏了这座村庄。", "The enemy troops ravaged this village."),
        ("请不要蹂躏草坪。", "Please do not trample the lawn."),
        ("战争蹂躏了许多家园。", "The war ravaged many homes."),
    ],
    "涧": [
        ("山涧里的水很清。", "The water in the mountain stream is very clear."),
        ("他们沿着溪涧往上走。", "They walked upstream along the mountain brook."),
        ("涧边开着小花。", "Small flowers bloomed beside the stream."),
    ],
    "涣": [
        ("他精神涣散，听不进课。", "His mind was scattered, and he could not take in the lesson."),
        ("队伍的士气有些涣散。", "The team's morale was somewhat slack."),
        ("休息以后，他不再那么涣散了。", "After a rest, he was no longer so distracted."),
    ],
    "酉": [
        ("酉时大约是下午五点到七点。", "The you hour is roughly five to seven in the afternoon."),
        ("他属鸡，也就是酉鸡。", "He was born in the year of the rooster, that is, the you rooster."),
        ("古书用酉来记时辰。", "Old books use you to mark the hour."),
    ],
    "秸": [
        ("田里堆着麦秸。", "Wheat straw is piled in the field."),
        ("农民把秸秆运回家。", "The farmer carried the stalks home."),
        ("这些秸可以当柴烧。", "This straw can be burned as fuel."),
    ],
    "捺": [
        ("他按捺不住心里的高兴。", "He could not hold back the joy in his heart."),
        ("写字时这一捺要写稳。", "When writing, this right-falling stroke must be steady."),
        ("她捺住性子，没有发火。", "She held her temper and did not get angry."),
    ],
    "荔": [
        ("夏天市场上有很多荔枝。", "In summer there are many lychees at the market."),
        ("她买了一袋荔枝。", "She bought a bag of lychees."),
        ("这种荔枝很甜。", "This kind of lychee is very sweet."),
    ],
    "蟆": [
        ("雨后草地上有一只蛤蟆。", "After the rain there was a toad on the grass."),
        ("孩子们蹲着看蛤蟆跳。", "The children squatted and watched the toad hop."),
        ("蛤蟆跳进了水里。", "The toad jumped into the water."),
    ],
    "缰": [
        ("他拉紧缰绳，马停了下来。", "He pulled the reins tight, and the horse stopped."),
        ("请把缰绳交给我。", "Please hand me the reins."),
        ("马没有缰绳就容易跑开。", "Without reins, a horse can easily run off."),
    ],
    "鸳": [
        ("湖上有一对鸳鸯。", "There is a pair of mandarin ducks on the lake."),
        ("鸳鸯常常成对出现。", "Mandarin ducks often appear in pairs."),
        ("她画了一对鸳鸯。", "She painted a pair of mandarin ducks."),
    ],
    "笙": [
        ("他会吹笙。", "He can play the sheng."),
        ("乐队里有笙。", "There is a sheng in the ensemble."),
        ("这支笙的声音很柔和。", "This sheng has a very soft sound."),
    ],
    "贰": [
        ("发票上写着贰佰元。", "The invoice says two hundred yuan."),
        ("请把金额写成贰拾。", "Please write the amount as twenty in the formal numeral."),
        ("合同上的贰不能涂改。", "The formal numeral two on the contract must not be altered."),
    ],
    "迢": [
        ("他千里迢迢来看父母。", "He came from far away to see his parents."),
        ("路途迢迢，他们走了三天。", "The road was long, and they walked for three days."),
        ("朋友从远方迢迢而来。", "A friend came from a distant place."),
    ],
    "羹": [
        ("奶奶做了一碗鸡蛋羹。", "Grandma made a bowl of egg custard."),
        ("这碗羹汤很烫。", "This bowl of thick soup is very hot."),
        ("他喝了一口莲子羹。", "He took a sip of the lotus-seed soup."),
    ],
    "蜈": [
        ("墙角有一条蜈蚣。", "There is a centipede in the corner."),
        ("他看见蜈蚣就走开了。", "He walked away when he saw the centipede."),
        ("蜈蚣爬得很快。", "The centipede crawls very fast."),
    ],
    "藕": [
        ("她买了一节莲藕。", "She bought a section of lotus root."),
        ("这道菜是炒藕片。", "This dish is stir-fried lotus-root slices."),
        ("莲藕汤很好喝。", "Lotus-root soup tastes good."),
    ],
    "戌": [
        ("戌时大约是晚上七点到九点。", "The xu hour is roughly seven to nine in the evening."),
        ("他属狗，也就是戌狗。", "He was born in the year of the dog, that is, the xu dog."),
        ("古书用戌来记时辰。", "Old books use xu to mark the hour."),
    ],
    "卯": [
        ("卯时大约是早上五点到七点。", "The mao hour is roughly five to seven in the morning."),
        ("木匠在木头上做了一个卯眼。", "The carpenter made a mortise in the wood."),
        ("他属兔，也就是卯兔。", "He was born in the year of the rabbit, that is, the mao rabbit."),
    ],
    "蝎": [
        ("石头下有一只蝎子。", "There is a scorpion under the stone."),
        ("被蝎子蜇了要去医院。", "If a scorpion stings you, you should go to the hospital."),
        ("他小心地避开那只蝎子。", "He carefully avoided that scorpion."),
    ],
    "蚌": [
        ("渔民从湖里捞起一只河蚌。", "The fisherman scooped a freshwater mussel out of the lake."),
        ("蚌壳里有时有珍珠。", "There is sometimes a pearl inside a mussel shell."),
        ("孩子们在沙滩上捡蚌壳。", "The children picked up mussel shells on the beach."),
    ],
    "鳖": [
        ("市场上有人卖甲鱼，也就是鳖。", "Someone at the market is selling softshell turtles."),
        ("这只鳖在水里慢慢爬。", "This softshell turtle crawled slowly in the water."),
        ("他在河边看见一只鳖。", "He saw a softshell turtle by the river."),
    ],
    "鸯": [
        ("湖面上的鸳鸯游过来了。", "The mandarin ducks on the lake swam over."),
        ("她分不清哪只是鸳，哪只是鸯。", "She cannot tell which one is the male mandarin duck and which is the female."),
        ("画里有鸳也有鸯。", "In the painting there is both a male and a female mandarin duck."),
    ],
    "黔": [
        ("黔是贵州的简称。", "Qian is the short name for Guizhou."),
        ("他从黔东南来到贵阳。", "He came to Guiyang from southeastern Guizhou."),
        ("黔菜常常带一点酸辣。", "Guizhou dishes often have a sour and spicy taste."),
    ],
    "垛": [
        ("城墙上有垛口。", "There are crenels on the city wall."),
        ("场院里有一个草垛。", "There is a haystack in the yard."),
        ("他把柴火码成一个垛。", "He stacked the firewood into a pile."),
    ],
    "掂": [
        ("他掂了掂这个包，觉得不重。", "He hefted the bag and felt it was not heavy."),
        ("你先掂量一下再决定。", "Weigh it up first, then decide."),
        ("她把苹果放在手里掂了掂。", "She weighed the apple in her hand."),
    ],
    "壬": [
        ("天干的第九位是壬。", "The ninth of the heavenly stems is ren."),
        ("那一年是壬申年。", "That year was a renshen year."),
        ("古书用壬来记年。", "Old books use ren to record the year."),
    ],
    "蚪": [
        ("池塘里有许多蝌蚪。", "There are many tadpoles in the pond."),
        ("蝌蚪长大后会变成青蛙。", "Tadpoles become frogs when they grow up."),
        ("孩子们在水边看蝌蚪。", "The children watched the tadpoles by the water."),
    ],
    "狰": [
        ("那只狗样子很狰狞。", "That dog looks fierce."),
        ("故事里的怪物面目狰狞。", "The monster in the story has a ferocious face."),
        ("他露出狰狞的笑容。", "He showed a vicious smile."),
    ],
    "梆": [
        ("夜里传来打梆子的声音。", "The sound of a watchman's rattle came in the night."),
        ("老人敲着梆子报时。", "The old man struck the wooden clapper to mark the time."),
        ("这出戏用梆子伴奏。", "This opera is accompanied by wooden clappers."),
    ],
    "樟": [
        ("路边有一棵樟树。", "There is a camphor tree by the road."),
        ("箱子里放了樟脑丸。", "Camphor balls were put in the box."),
        ("樟木箱子不容易生虫。", "A camphor-wood chest does not easily get insects."),
    ],
    "臼": [
        ("奶奶用石臼捣蒜。", "Grandma crushes garlic with a stone mortar."),
        ("他打球时肩膀脱臼了。", "He dislocated his shoulder while playing ball."),
        ("这个臼已经用了很多年。", "This mortar has been used for many years."),
    ],
    "癣": [
        ("他脚上长了癣，去看医生。", "He got ringworm on his foot and went to the doctor."),
        ("这种药膏可以治癣。", "This ointment can treat ringworm."),
        ("医生说这是体癣。", "The doctor said this is ringworm on the body."),
    ],
    "彤": [
        ("晚霞红彤彤的。", "The evening clouds are bright red."),
        ("孩子的脸冻得红彤彤。", "The child's face was bright red from the cold."),
        ("炉火红彤彤，屋里很暖。", "The stove fire was glowing red, and the room was warm."),
    ],
    "蚣": [
        ("他在墙上看见一条蜈蚣。", "He saw a centipede on the wall."),
        ("蜈蚣有很多脚。", "A centipede has many legs."),
        ("请把那条蜈蚣赶出去。", "Please drive that centipede outside."),
    ],
    "蝌": [
        ("小朋友在池边找蝌蚪。", "The children looked for tadpoles by the pond."),
        ("蝌蚪有一条小尾巴。", "A tadpole has a little tail."),
        ("春天池塘里蝌蚪很多。", "In spring there are many tadpoles in the pond."),
    ],
    "砚": [
        ("书桌上有一方砚台。", "There is an inkstone on the desk."),
        ("他在砚台上磨墨。", "He ground ink on the inkstone."),
        ("这方砚是石头做的。", "This inkstone is made of stone."),
    ],
    "耙": [
        ("农民用耙平地。", "The farmer uses a harrow to level the ground."),
        ("他把耙子靠在墙上。", "He leaned the rake against the wall."),
        ("这块地已经耙过了。", "This field has already been harrowed."),
    ],
    "秆": [
        ("地里留下许多麦秆。", "Many wheat stalks were left in the field."),
        ("她用秸秆编了一个垫子。", "She wove a mat from stalks."),
        ("风吹得草秆东倒西歪。", "The wind bent the grass stalks this way and that."),
    ],
    "锹": [
        ("他拿着铁锹去挖土。", "He took a shovel to dig earth."),
        ("请把锹放回工具房。", "Please put the shovel back in the tool shed."),
        ("这把锹有点钝了。", "This shovel is a bit blunt."),
    ],
    "糠": [
        ("米糠可以喂鸡。", "Rice bran can be used to feed chickens."),
        ("他把谷糠扫到一边。", "He swept the chaff to one side."),
        ("这种饼干里加了麦糠。", "Wheat bran was added to these biscuits."),
    ],
    "闰": [
        ("今年是闰年，二月有二十九天。", "This year is a leap year, so February has twenty-nine days."),
        ("农历有时候会有闰月。", "The lunar calendar sometimes has a leap month."),
        ("闰年比平常年多一天。", "A leap year has one more day than an ordinary year."),
    ],
    "椿": [
        ("春天可以吃香椿。", "In spring one can eat Chinese toon shoots."),
        ("院子里有一棵香椿树。", "There is a Chinese toon tree in the courtyard."),
        ("她炒了一盘香椿鸡蛋。", "She stir-fried Chinese toon with eggs."),
    ],
    "鲫": [
        ("河里有很多鲫鱼。", "There are many crucian carp in the river."),
        ("奶奶做了一锅鲫鱼汤。", "Grandma made a pot of crucian-carp soup."),
        ("他钓到一条小鲫鱼。", "He caught a small crucian carp."),
    ],
    "锰": [
        ("这种电池含有锰。", "This battery contains manganese."),
        ("钢里有时会加入锰。", "Manganese is sometimes added to steel."),
        ("这座山里有锰矿。", "There is a manganese mine in this mountain."),
    ],
    "镐": [
        ("工人用镐刨地。", "The worker uses a pickaxe to break the ground."),
        ("请把镐靠在墙边。", "Please lean the pickaxe against the wall."),
        ("这把镐很重。", "This pickaxe is very heavy."),
    ],
    "埂": [
        ("他沿着田埂往家走。", "He walked home along the ridge between the fields."),
        ("雨后田埂有点滑。", "After the rain the field ridge is a bit slippery."),
        ("孩子们在田埂上跑。", "The children ran along the field ridge."),
    ],
    "柑": [
        ("冬天市场上有很多柑橘。", "In winter there are many mandarin oranges at the market."),
        ("她剥开一个柑子。", "She peeled a mandarin orange."),
        ("这种柑很甜。", "This kind of mandarin is very sweet."),
    ],
    "舀": [
        ("他用勺子舀汤。", "He ladled the soup with a spoon."),
        ("请帮我舀一碗饭。", "Please scoop a bowl of rice for me."),
        ("她从缸里舀出水来。", "She ladled water out of the vat."),
    ],
    "箕": [
        ("奶奶用簸箕收垃圾。", "Grandma uses a dustpan to collect the rubbish."),
        ("他把土装进簸箕。", "He put the dirt into the dustpan."),
        ("请把簸箕递给我。", "Please pass me the dustpan."),
    ],
    "叁": [
        ("发票上写着叁佰元。", "The invoice says three hundred yuan."),
        ("请把金额写成叁拾。", "Please write the amount as thirty in the formal numeral."),
        ("合同上的叁不能涂改。", "The formal numeral three on the contract must not be altered."),
    ],
    "癸": [
        ("天干的最后一位是癸。", "The last of the heavenly stems is gui."),
        ("那一年是癸酉年。", "That year was a guiyou year."),
        ("古书用癸来记年。", "Old books use gui to record the year."),
    ],
    "铛": [
        ("铃铛铛铛地响。", "The little bell rang with a clang."),
        ("锅铲碰到锅边，发出铛的一声。", "The spatula hit the side of the wok with a clang."),
        ("门外的铃铛又铛铛响了。", "The bell outside the door clanged again."),
    ],
    "箩": [
        ("她提着竹箩去买菜。", "She carried a bamboo basket to buy vegetables."),
        ("箩里装满了青菜。", "The basket was filled with greens."),
        ("请把箩筐放在门口。", "Please put the basket by the door."),
    ],
    "矾": [
        ("有些明矾可以用来净水。", "Some alum can be used to purify water."),
        ("他在店里买了一包明矾。", "He bought a packet of alum at the shop."),
        ("这种粉里含有矾。", "This powder contains alum."),
    ],
    "嘹": [
        ("远处传来嘹亮的歌声。", "Loud, clear singing came from far away."),
        ("号声嘹亮，大家都听见了。", "The bugle call was clear and loud, and everyone heard it."),
        ("孩子们的歌声很嘹亮。", "The children's singing was bright and loud."),
    ],
    "壹": [
        ("发票上写着壹佰元。", "The invoice says one hundred yuan."),
        ("请把金额写成壹拾。", "Please write the amount as ten in the formal numeral."),
        ("合同上的壹不能涂改。", "The formal numeral one on the contract must not be altered."),
    ],
    "馏": [
        ("工厂用蒸馏的方法取水。", "The factory uses distillation to obtain water."),
        ("这种液体需要再蒸馏一次。", "This liquid needs to be distilled once more."),
        ("蒸馏水比普通水更干净。", "Distilled water is cleaner than ordinary water."),
    ],
    "唁": [
        ("朋友来吊唁，安慰他的家人。", "Friends came to offer condolences and comfort his family."),
        ("他写了一封唁电。", "He sent a message of condolence."),
        ("许多人前来唁问。", "Many people came to express their sympathy."),
    ],
    "誊": [
        ("请把这篇稿子誊写一遍。", "Please copy this manuscript out once."),
        ("他认真誊清了笔记。", "He carefully made a clean copy of his notes."),
        ("老师让学生誊写生词。", "The teacher asked the students to copy out the new words."),
    ],
    "玖": [
        ("发票上写着玖拾元。", "The invoice says ninety yuan."),
        ("请把金额写成玖佰。", "Please write the amount as nine hundred in the formal numeral."),
        ("合同上的玖不能涂改。", "The formal numeral nine on the contract must not be altered."),
    ],
    "捌": [
        ("发票上写着捌拾元。", "The invoice says eighty yuan."),
        ("请把金额写成捌佰。", "Please write the amount as eight hundred in the formal numeral."),
        ("合同上的捌不能涂改。", "The formal numeral eight on the contract must not be altered."),
    ],
    "柒": [
        ("发票上写着柒拾元。", "The invoice says seventy yuan."),
        ("请把金额写成柒佰。", "Please write the amount as seven hundred in the formal numeral."),
        ("合同上的柒不能涂改。", "The formal numeral seven on the contract must not be altered."),
    ],
    "錯": [
        ("這是我的錯。", "This is my mistake."),
        ("你寫錯了一個字。", "You wrote one character wrong."),
        ("請把錯字改正。", "Please correct the wrong character."),
    ],
    "見": [
        ("我明天去見老師。", "I will go to see the teacher tomorrow."),
        ("很高興見到你。", "I am glad to see you."),
        ("你看見那本書了嗎？", "Did you see that book?"),
    ],
    "約": [
        ("我們約好明天見面。", "We agreed to meet tomorrow."),
        ("他和朋友有一個約會。", "He has an appointment with a friend."),
        ("請你約一下時間。", "Please set a time."),
    ],
    "愛": [
        ("我愛我的家人。", "I love my family."),
        ("她很愛吃水果。", "She loves eating fruit."),
        ("孩子愛聽這個故事。", "The child loves listening to this story."),
    ],
}