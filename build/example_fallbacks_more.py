"""More hand-checked sentences for cards whose corpus picks were thin or poor."""

from __future__ import annotations

MORE_FALLBACKS: dict[str, list[tuple[str, str]]] = {
    "宋": [
        ("宋朝的瓷器很有名。", "Song dynasty porcelain is very famous."),
        ("博物馆里有一件宋代的碗。", "There is a Song dynasty bowl in the museum."),
        ("他姓宋，在图书馆工作。", "His surname is Song; he works in the library."),
    ],
    "秦": [
        ("秦始皇统一了中国。", "Qin Shi Huang unified China."),
        ("秦朝的时间不长。", "The Qin dynasty did not last long."),
        ("他姓秦，是我的同学。", "His surname is Qin; he is my classmate."),
    ],
    "彭": [
        ("我朋友姓彭。", "My friend's surname is Peng."),
        ("彭老师今天有课。", "Teacher Peng has class today."),
        ("请把书还给彭先生。", "Please return the book to Mr. Peng."),
    ],
    "邓": [
        ("我邻居姓邓。", "My neighbor's surname is Deng."),
        ("邓老师在办公室。", "Teacher Deng is in the office."),
        ("请叫邓小姐来一下。", "Please ask Miss Deng to come over."),
    ],
    "魏": [
        ("他姓魏，刚搬到这里。", "His surname is Wei; he just moved here."),
        ("魏老师说话很慢。", "Teacher Wei speaks slowly."),
        ("三国里有魏国。", "Among the Three Kingdoms there was the state of Wei."),
    ],
    "冯": [
        ("我同事姓冯。", "My colleague's surname is Feng."),
        ("冯老师明天请假。", "Teacher Feng is taking leave tomorrow."),
        ("请把票给冯先生。", "Please give the ticket to Mr. Feng."),
    ],
    "侯": [
        ("我同学姓侯。", "My classmate's surname is Hou."),
        ("侯老师今天来得很早。", "Teacher Hou came very early today."),
        ("请告诉侯先生会议开始了。", "Please tell Mr. Hou the meeting has started."),
    ],
    "郭": [
        ("我朋友姓郭。", "My friend's surname is Guo."),
        ("郭老师教我们数学。", "Teacher Guo teaches us math."),
        ("请把雨伞还给郭小姐。", "Please return the umbrella to Miss Guo."),
    ],
    "玲": [
        ("她的名字叫美玲。", "Her name is Meiling."),
        ("玲玲是一个常见的小名。", "Lingling is a common pet name."),
        ("玉器相碰，发出玲玲的声音。", "The jade pieces touched and made a tinkling sound."),
    ],
    "薛": [
        ("我同学姓薛。", "My classmate's surname is Xue."),
        ("薛老师下午有空。", "Teacher Xue is free this afternoon."),
        ("请把名单交给薛先生。", "Please give the list to Mr. Xue."),
    ],
    "潘": [
        ("我邻居姓潘。", "My neighbor's surname is Pan."),
        ("潘老师今天没来。", "Teacher Pan did not come today."),
        ("请叫潘先生接电话。", "Please ask Mr. Pan to take the call."),
    ],
    "昭": [
        ("这件事已经昭然若揭。", "This matter is already completely obvious."),
        ("他希望冤案能够昭雪。", "He hopes the unjust case can be cleared."),
        ("阳光昭昭，路上很亮。", "The sunlight is bright, and the road is well lit."),
    ],
    "淫": [
        ("这些天淫雨不断，衣服很难干。", "These days the excessive rain has not stopped, and clothes are hard to dry."),
        ("不要沉溺于淫乐。", "Do not indulge in decadent pleasures."),
        ("古书里说久雨为淫雨。", "Old books call prolonged rain yin rain."),
    ],
    "姚": [
        ("我朋友姓姚。", "My friend's surname is Yao."),
        ("姚老师教我们汉语。", "Teacher Yao teaches us Chinese."),
        ("请把文件交给姚小姐。", "Please give the document to Miss Yao."),
    ],
    "蒲": [
        ("河边长着许多蒲草。", "Many cattails grow by the river."),
        ("她买了一把蒲扇。", "She bought a cattail-leaf fan."),
        ("端午时有人把蒲叶挂在门上。", "At Duanwu some people hang cattail leaves on the door."),
    ],
    "绢": [
        ("她用手绢擦了擦汗。", "She wiped her sweat with a handkerchief."),
        ("这块绢很薄。", "This piece of thin silk is very thin."),
        ("请把绢花放进盒子。", "Please put the silk flower into the box."),
    ],
    "冀": [
        ("冀是河北的简称。", "Ji is the short name for Hebei."),
        ("他从冀中来到北京。", "He came to Beijing from central Hebei."),
        ("冀菜比较咸。", "Hebei dishes are rather salty."),
    ],
    "蜀": [
        ("蜀是四川的简称。", "Shu is the short name for Sichuan."),
        ("他喜欢吃蜀菜。", "He likes Sichuan dishes."),
        ("三国里有蜀国。", "Among the Three Kingdoms there was the state of Shu."),
    ],
    "憎": [
        ("他憎恨说谎。", "He detests lying."),
        ("大家憎恨这种不公平。", "Everyone detests this kind of unfairness."),
        ("她脸上露出憎恨的神情。", "A look of hatred appeared on her face."),
    ],
    "淑": [
        ("她为人淑静，说话很轻。", "She is gentle and quiet, and she speaks softly."),
        ("奶奶夸她是个淑女。", "Grandma praised her as a gentle young woman."),
        ("这个名字里的淑有善良的意思。", "The shu in this name means kind and virtuous."),
    ],
    "哉": [
        ("善哉，你说得对。", "Good indeed; what you said is right."),
        ("古书里常用哉表示感叹。", "Old books often use zai to show exclamation."),
        ("他叹道：难哉！", "He sighed: How hard it is!"),
    ],
    "茵": [
        ("公园里绿茵茵的。", "The park is a lush green."),
        ("孩子们在绿茵场上踢球。", "The children are playing football on the green field."),
        ("春天草地一片绿茵。", "In spring the grassland is a stretch of green."),
    ],
    "嘶": [
        ("马在门外嘶叫。", "The horse is neighing outside the door."),
        ("他喊得声嘶力竭。", "He shouted until his voice was hoarse."),
        ("远处传来马嘶。", "A horse's neigh came from far away."),
    ],
    "蚕": [
        ("孩子在盒子里养蚕。", "The child is raising silkworms in a box."),
        ("蚕吃桑叶。", "Silkworms eat mulberry leaves."),
        ("春天到了，蚕开始吐丝。", "Spring has come, and the silkworms have begun to spin silk."),
    ],
    "菱": [
        ("湖里长着菱角。", "Water caltrops grow in the lake."),
        ("她买了一袋菱角。", "She bought a bag of water caltrops."),
        ("这种菱很好吃。", "This kind of water caltrop tastes good."),
    ],
    "晌": [
        ("他睡了一晌午。", "He slept through the midday hours."),
        ("半晌他才回答。", "Only after a good while did he answer."),
        ("晌午的太阳很晒。", "The midday sun is very strong."),
    ],
    "襟": [
        ("他衣服的前襟湿了。", "The front of his jacket is wet."),
        ("她胸襟开阔，很少生气。", "She is broad-minded and rarely gets angry."),
        ("请把衣襟整理好。", "Please straighten the lapel."),
    ],
    "裳": [
        ("天冷了，多穿一件衣裳。", "It's getting cold, so put on one more piece of clothing."),
        ("她把衣裳洗干净了。", "She washed the clothes clean."),
        ("孩子的衣裳有点小了。", "The child's clothes are a bit small now."),
    ],
    "碱": [
        ("这种水碱性很强。", "This water is strongly alkaline."),
        ("肥皂里有碱。", "There is alkali in soap."),
        ("做馒头有时要放一点碱。", "When making steamed buns, a little alkali is sometimes added."),
    ],
    "黯": [
        ("灯光有点黯淡。", "The light is a bit dim."),
        ("他神色黯然，一句话也不说。", "He looked downcast and did not say a word."),
        ("旧照片的颜色已经黯了。", "The colors of the old photo have already faded."),
    ],
    "粟": [
        ("仓库里堆着粟米。", "Millet is piled in the storehouse."),
        ("这句话不过是沧海一粟。", "This remark is only a drop in the ocean."),
        ("他姓粟，住在城西。", "His surname is Su; he lives in the west of the city."),
    ],
    "叩": [
        ("他轻轻叩了叩门。", "He knocked lightly on the door."),
        ("客人叩门，孩子去开。", "A guest knocked, and the child went to open the door."),
        ("请先叩门，再进来。", "Please knock first, then come in."),
    ],
    "莺": [
        ("春天能听到黄莺叫。", "In spring you can hear the oriole."),
        ("柳树上有一只莺。", "There is an oriole in the willow tree."),
        ("莺的歌声很好听。", "The oriole's song is pleasant to hear."),
    ],
    "伶": [
        ("她口齿伶俐。", "She is fluent and clever with words."),
        ("这个孩子很伶俐。", "This child is clever and quick."),
        ("从前唱戏的人也叫伶人。", "In former times opera performers were also called ling."),
    ],
    "坤": [
        ("八卦里有坤卦。", "Among the eight trigrams there is the kun trigram."),
        ("他扭转乾坤，把事情办成了。", "He turned the situation around and got the matter done."),
        ("坤在古书里常代表地。", "In old books, kun often stands for the earth."),
    ],
    "啼": [
        ("孩子夜里啼哭。", "The child cried at night."),
        ("公鸡在早上啼叫。", "The rooster crows in the morning."),
        ("她啼笑皆非，不知道说什么。", "She did not know whether to cry or laugh, and did not know what to say."),
    ],
    "禀": [
        ("他向父母禀告了这件事。", "He reported this matter to his parents."),
        ("请把结果禀报经理。", "Please report the result to the manager."),
        ("他禀性老实，不会说谎。", "He is honest by nature and does not lie."),
    ],
    "摹": [
        ("学生在摹写这幅画。", "The student is copying this painting."),
        ("他临摹了老师的字。", "He copied the teacher's handwriting."),
        ("请不要摹仿别人的签名。", "Please do not imitate someone else's signature."),
    ],
    "氯": [
        ("这种消毒水含有氯。", "This disinfectant contains chlorine."),
        ("游泳池的水里有氯。", "There is chlorine in the swimming-pool water."),
        ("氯气有刺激性气味。", "Chlorine gas has a sharp smell."),
    ],
    "锥": [
        ("他用锥子在木头上钻孔。", "He used an awl to make a hole in the wood."),
        ("请把锥子递给我。", "Please pass me the awl."),
        ("这个圆锥体很好认。", "This cone shape is easy to recognize."),
    ],
    "庚": [
        ("天干的第七位是庚。", "The seventh of the heavenly stems is geng."),
        ("请问您贵庚？", "May I ask your age?"),
        ("古书用庚来记年。", "Old books use geng to record the year."),
    ],
    "悍": [
        ("这支球队很强悍。", "This team is very tough."),
        ("他说话凶悍，大家都不喜欢。", "He speaks fiercely, and nobody likes it."),
        ("战士们短小精悍，行动很快。", "The soldiers are compact and tough, and they move quickly."),
    ],
    "硝": [
        ("火药里有硝。", "There is saltpeter in gunpowder."),
        ("战争过后，城里还有硝烟。", "After the war, smoke of battle still hung over the city."),
        ("工人用硝来加工皮革。", "Workers use saltpeter to process leather."),
    ],
    "疮": [
        ("他手上长了一个疮。", "A sore grew on his hand."),
        ("医生给伤口上了药，免得成疮。", "The doctor put medicine on the wound so it would not become a sore."),
        ("这种疮要保持干净。", "This kind of sore needs to be kept clean."),
    ],
    "悖": [
        ("他的做法与规定相悖。", "His action runs counter to the rules."),
        ("这句话听起来有点悖理。", "This sentence sounds somewhat contrary to reason."),
        ("不要做悖逆父母的事。", "Do not do things that defy your parents."),
    ],
    "亥": [
        ("亥时大约是晚上九点到十一点。", "The hai hour is roughly nine to eleven at night."),
        ("他属猪，也就是亥猪。", "He was born in the year of the pig, that is, the hai pig."),
        ("古书用亥来记时辰。", "Old books use hai to mark the hour."),
    ],
    "薇": [
        ("院子里开着紫薇花。", "Crape myrtle is blooming in the courtyard."),
        ("她买了一盆紫薇。", "She bought a pot of crape myrtle."),
        ("夏天紫薇开得很盛。", "In summer the crape myrtle blooms thickly."),
    ],
    "臀": [
        ("他坐得太久，臀部有些疼。", "He sat too long, so his buttocks hurt a little."),
        ("请不要拍孩子的臀部。", "Please do not slap the child's bottom."),
        ("医生检查了他的臀部。", "The doctor examined his hips."),
    ],
    "疹": [
        ("孩子身上出了疹子。", "The child broke out in a rash."),
        ("医生说这是麻疹。", "The doctor said this is measles."),
        ("疹子要保持清洁。", "The rash needs to be kept clean."),
    ],
    "胰": [
        ("医生检查了他的胰腺。", "The doctor examined his pancreas."),
        ("胰岛素可以帮助控制血糖。", "Insulin can help control blood sugar."),
        ("胰腺在肚子里面。", "The pancreas is inside the abdomen."),
    ],
    "亢": [
        ("他声音高亢，全场都听见了。", "His voice was loud and clear, and the whole hall heard it."),
        ("会场里气氛高亢。", "The atmosphere in the hall was excited."),
        ("他情绪亢奋，一夜没睡。", "He was overexcited and did not sleep all night."),
    ],
    "轧": [
        ("路上车辆来回轧过，路面很平。", "Vehicles rolled back and forth over the road, and the surface is very flat."),
        ("小心，别让车轧到脚。", "Be careful; don't let the car run over your foot."),
        ("机器把钢板轧薄了。", "The machine rolled the steel plate thin."),
    ],
    "蝗": [
        ("地里飞来许多蝗虫。", "Many locusts flew into the field."),
        ("蝗虫吃掉了庄稼。", "The locusts ate the crops."),
        ("农民在赶蝗虫。", "The farmers are driving the locusts away."),
    ],
    "赣": [
        ("赣是江西的简称。", "Gan is the short name for Jiangxi."),
        ("赣江从这座城市流过。", "The Gan River flows through this city."),
        ("他喜欢吃赣菜。", "He likes Jiangxi dishes."),
    ],
    "闽": [
        ("闽是福建的简称。", "Min is the short name for Fujian."),
        ("他会说闽南话。", "He can speak Southern Min."),
        ("闽菜比较清淡。", "Fujian dishes are relatively light."),
    ],
    "茸": [
        ("桃子表面毛茸茸的。", "The surface of a peach is fuzzy."),
        ("小鸡一身茸毛。", "The chick is covered in down."),
        ("这件毛衣摸起来很茸。", "This sweater feels soft and downy."),
    ],
    "骡": [
        ("老人牵着一头骡子。", "The old man is leading a mule."),
        ("骡子能驮很多东西。", "A mule can carry a lot of things."),
        ("他把袋子放在骡背上。", "He put the bags on the mule's back."),
    ],
    "篡": [
        ("他企图篡改记录。", "He tried to falsify the records."),
        ("历史不能被篡改。", "History must not be tampered with."),
        ("请不要篡改别人的文章。", "Please do not alter someone else's article."),
    ],
    "漓": [
        ("桂林的漓江很美。", "The Li River in Guilin is beautiful."),
        ("雨下得淋漓，路上都是水。", "The rain poured down, and the road was covered with water."),
        ("演员们表演得淋漓尽致。", "The actors performed to the fullest."),
    ],
    "吠": [
        ("狗在门口吠叫。", "The dog is barking at the door."),
        ("夜里忽然传来犬吠。", "Suddenly a dog's bark came in the night."),
        ("别怕，那只狗只是在吠。", "Don't be afraid; that dog is only barking."),
    ],
    "埠": [
        ("上海从前是一个大商埠。", "Shanghai used to be a great trading port."),
        ("船停在埠头。", "The boat is docked at the wharf."),
        ("这座港口是重要的商埠。", "This harbor is an important trading port."),
    ],
    "啄": [
        ("小鸟在啄米。", "The little bird is pecking at the rice."),
        ("啄木鸟正在啄树干。", "The woodpecker is pecking the tree trunk."),
        ("鸡在院子里啄食。", "The chickens are pecking for food in the yard."),
    ],
    "搔": [
        ("他搔了搔头，想不出答案。", "He scratched his head and could not think of the answer."),
        ("蚊子咬了，不要用力搔。", "If a mosquito bites you, do not scratch hard."),
        ("她轻轻搔了搔手臂。", "She lightly scratched her arm."),
    ],
    "狞": [
        ("那只狗样子很狰狞。", "That dog looks fierce."),
        ("他露出狞笑。", "He showed a vicious grin."),
        ("故事里的野兽面目狰狞。", "The beast in the story has a ferocious face."),
    ],
    "捶": [
        ("他生气地捶了一下桌子。", "He angrily pounded the table once."),
        ("奶奶让他帮忙捶背。", "Grandma asked him to pound her back for her."),
        ("请不要捶门。", "Please do not pound on the door."),
    ],
    "澎": [
        ("他们坐船去澎湖。", "They took a boat to Penghu."),
        ("大海澎湃，浪很高。", "The sea was surging, and the waves were high."),
        ("听到这个消息，他心里十分澎湃。", "Hearing the news, his heart was deeply stirred."),
    ],
    "氮": [
        ("空气里大部分是氮气。", "Most of the air is nitrogen."),
        ("植物生长需要氮。", "Plants need nitrogen to grow."),
        ("这种肥料含氮。", "This fertilizer contains nitrogen."),
    ],
    "诲": [
        ("老师诲人不倦。", "The teacher teaches tirelessly."),
        ("他记住了老师的教诲。", "He remembered the teacher's teaching."),
        ("父母常常教诲孩子要诚实。", "Parents often teach their children to be honest."),
    ],
    "墩": [
        ("门口有一个石墩。", "There is a stone block by the door."),
        ("他坐在木墩上休息。", "He sat on a wooden stump to rest."),
        ("桥墩立在河水里。", "The bridge pier stands in the river."),
    ],
    "俐": [
        ("她口齿伶俐。", "She is fluent and clever with words."),
        ("这个孩子聪明伶俐。", "This child is bright and clever."),
        ("他办事俐落，很快就做完了。", "He works nimbly and finished quickly."),
    ],
    "琅": [
        ("店里的商品琳琅满目。", "The goods in the shop are a dazzling array."),
        ("书架上琳琅满目，都是书。", "The bookshelf is filled with a splendid array of books."),
        ("孩子们琅琅地读书。", "The children read aloud in clear voices."),
    ],
    "羔": [
        ("草地上有一只小羊羔。", "There is a little lamb on the grass."),
        ("羊羔跟在母羊后面。", "The lamb followed behind the ewe."),
        ("孩子们喜欢看羊羔。", "The children like looking at the lambs."),
    ],
    "渲": [
        ("夕阳把海面渲染成黄色。", "The sunset dyed the sea yellow."),
        ("他渲染了这件事的严重性。", "He played up the seriousness of this matter."),
        ("画家在纸上渲染颜色。", "The painter washed color onto the paper."),
    ],
    "茧": [
        ("蚕吐丝做成茧。", "The silkworm spins silk and makes a cocoon."),
        ("他手上磨出了茧子。", "Calluses formed on his hands."),
        ("盒子里有一个蚕茧。", "There is a silkworm cocoon in the box."),
    ],
    "帚": [
        ("请把扫帚放在门后面。", "Please put the broom behind the door."),
        ("她用扫帚扫地。", "She sweeps the floor with a broom."),
        ("这把扫帚有点旧了。", "This broom is a bit old."),
    ],
    "唆": [
        ("不要教唆孩子说谎。", "Do not egg children on to lie."),
        ("他受人挑唆，才说了那些话。", "He said those words only because someone egged him on."),
        ("奶奶说话有点啰唆，但都是好意。", "Grandma is a bit long-winded, but she means well."),
    ],
    "吮": [
        ("婴儿在吮手指。", "The baby is sucking his fingers."),
        ("孩子用吸管吮果汁。", "The child sucked juice through a straw."),
        ("蜜蜂在花上吮蜜。", "The bee is sucking nectar from the flower."),
    ],
    "恬": [
        ("她过着恬静的生活。", "She lives a quiet and peaceful life."),
        ("乡村的夜晚很恬静。", "The village night is calm and quiet."),
        ("他脸上带着恬淡的笑容。", "He wore a calm, mild smile."),
    ],
    "憨": [
        ("这位老人很憨厚。", "This old man is simple and honest."),
        ("孩子憨憨地笑了。", "The child smiled innocently."),
        ("他样子有点憨，心却很细。", "He looks a bit naive, but he is very careful."),
    ],
    "瞳": [
        ("医生看了看他的瞳孔。", "The doctor looked at his pupils."),
        ("猫的瞳孔在夜里变大。", "A cat's pupils grow larger at night."),
        ("强光下瞳孔会缩小。", "Pupils shrink in strong light."),
    ],
    "藐": [
        ("我们不应该藐视任何对手。", "We should not look down on any opponent."),
        ("他藐视困难，继续往前走。", "He scorned the difficulty and kept going."),
        ("不要藐视小问题。", "Do not belittle small problems."),
    ],
    "渤": [
        ("渤海在中国北方。", "The Bohai Sea is in northern China."),
        ("他们去渤海湾看海。", "They went to the Bohai gulf to see the sea."),
        ("渤海上的风很大。", "The wind on the Bohai Sea is strong."),
    ],
    "坯": [
        ("工人在做土坯。", "The workers are making adobe bricks."),
        ("这间房还是毛坯。", "This apartment is still an unfinished shell."),
        ("他把泥坯放在太阳下晒。", "He put the clay blank out in the sun to dry."),
    ],
    "峦": [
        ("远处山峦起伏。", "Mountain ridges rise and fall in the distance."),
        ("雨后山峦更清楚了。", "After the rain the mountain ridges were clearer."),
        ("他们走进层峦之间。", "They walked into the layered mountain ridges."),
    ],
    "茬": [
        ("地里还留着麦茬。", "Wheat stubble is still left in the field."),
        ("她总是找邻居的茬。", "She is always finding fault with her neighbor."),
        ("这是今年的头茬菜。", "This is the first crop of vegetables this year."),
    ],
    "撵": [
        ("妈妈把猫撵出了厨房。", "Mom drove the cat out of the kitchen."),
        ("请不要撵客人走。", "Please do not drive the guest away."),
        ("他被从队伍里撵了出去。", "He was driven out of the group."),
    ],
    "瘪": [
        ("轮胎瘪了，车骑不动。", "The tire is flat, so the bike cannot be ridden."),
        ("气球慢慢瘪了。", "The balloon slowly deflated."),
        ("这个盒子被压瘪了。", "This box was crushed flat."),
    ],
    "湃": [
        ("大海澎湃，浪很高。", "The sea was surging, and the waves were high."),
        ("他心情澎湃，久久不能平静。", "His heart was stirred and could not calm down for a long time."),
        ("江水澎湃地流着。", "The river water flowed turbulently."),
    ],
    "镰": [
        ("农民拿着镰刀割麦。", "The farmer is cutting wheat with a sickle."),
        ("请把镰刀收好。", "Please put the sickle away safely."),
        ("这把镰刀很锋利。", "This sickle is very sharp."),
    ],
    "羚": [
        ("草原上有羚羊。", "There are antelopes on the grassland."),
        ("羚羊跑得很快。", "Antelopes run very fast."),
        ("孩子们在动物园看见了羚羊。", "The children saw antelopes at the zoo."),
    ],
    "跛": [
        ("他脚受伤了，走路有点跛。", "He hurt his foot and walks with a slight limp."),
        ("那匹马有点跛。", "That horse is a bit lame."),
        ("他跛着脚走回家。", "He limped home."),
    ],
    "瘸": [
        ("他脚受伤了，走路有点瘸。", "He hurt his foot and limps a little when he walks."),
        ("那条狗的后腿有点瘸。", "That dog's hind leg is a bit lame."),
        ("他瘸着腿上了楼。", "He went upstairs with a limp."),
    ],
    "蔗": [
        ("甘蔗是甜的。", "Sugar cane is sweet."),
        ("他买了一根甘蔗。", "He bought a stalk of sugar cane."),
        ("南方种了很多甘蔗。", "A lot of sugar cane is grown in the south."),
    ],
    "篓": [
        ("她提着竹篓去买菜。", "She carried a bamboo basket to buy vegetables."),
        ("篓里装满了鱼。", "The basket was filled with fish."),
        ("请把纸篓放在桌边。", "Please put the wastebasket beside the desk."),
    ],
    "谆": [
        ("老师谆谆教导我们要诚实。", "The teacher earnestly taught us to be honest."),
        ("他记住了父母的谆谆教诲。", "He remembered his parents' earnest teachings."),
        ("奶奶谆谆地嘱咐他路上小心。", "Grandma earnestly told him to be careful on the road."),
    ],
    "娄": [
        ("你捅娄子了。", "You messed up."),
        ("他姓娄，是新来的同事。", "His surname is Lou; he is a new colleague."),
        ("这件事可别再出娄子。", "Don't let this matter go wrong again."),
    ],
    "玷": [
        ("这个污点玷污了他的名声。", "This stain blemished his reputation."),
        ("不要玷污别人的名誉。", "Do not sully someone else's reputation."),
        ("白墙上有一点玷污。", "There is a small stain on the white wall."),
    ],
    "馍": [
        ("他买了两个馍。", "He bought two steamed buns."),
        ("北方人常吃馍。", "People in the north often eat steamed bread."),
        ("这个馍还热着。", "This steamed bun is still hot."),
    ],
    "焊": [
        ("他会焊这个电路。", "He can solder this circuit."),
        ("工人在焊接钢管。", "The workers are welding the steel pipes."),
        ("请把焊好的零件放在桌上。", "Please put the welded parts on the table."),
    ],
    "蚓": [
        ("雨后地上有蚯蚓。", "After the rain there are earthworms on the ground."),
        ("蚯蚓在土里松土。", "Earthworms loosen the soil."),
        ("孩子看见蚯蚓，蹲下来看。", "The child saw an earthworm and squatted down to look."),
    ],
    "蚯": [
        ("雨后地上有蚯蚓。", "After the rain there are earthworms on the ground."),
        ("蚯蚓没有脚。", "An earthworm has no legs."),
        ("他把蚯蚓放回土里。", "He put the earthworm back into the soil."),
    ],
    "榕": [
        ("路边有一棵大榕树。", "There is a big banyan tree by the road."),
        ("榕树的树荫很大。", "The banyan tree gives a lot of shade."),
        ("孩子们在榕树下玩。", "The children played under the banyan tree."),
    ],
    "糯": [
        ("这种米是糯米。", "This kind of rice is glutinous rice."),
        ("她包了糯米粽子。", "She wrapped glutinous-rice dumplings."),
        ("这块点心很软糯。", "This pastry is soft and glutinous."),
    ],
    "韭": [
        ("他买了一把韭菜。", "He bought a bunch of Chinese chives."),
        ("韭菜炒鸡蛋很好吃。", "Chinese chives stir-fried with eggs taste good."),
        ("园子里种着韭菜。", "Chinese chives are growing in the garden."),
    ],
    "芋": [
        ("她买了几个芋头。", "She bought several taro roots."),
        ("芋头煮熟了很好吃。", "Taro tastes good when cooked."),
        ("南方人常吃芋头。", "People in the south often eat taro."),
    ],
    "豺": [
        ("山上有豺狼。", "There are jackals and wolves in the mountains."),
        ("故事里的豺很狡猾。", "The jackal in the story is very cunning."),
        ("夜里要小心豺狼。", "At night one must watch out for jackals and wolves."),
    ],
    "荤": [
        ("他很少吃荤。", "He rarely eats meat."),
        ("这道菜是荤菜。", "This dish is a meat dish."),
        ("菜单上有荤有素。", "The menu has both meat dishes and vegetable dishes."),
    ],
    "榔": [
        ("他用榔头钉钉子。", "He used a hammer to drive the nail."),
        ("请把榔头递给我。", "Please pass me the hammer."),
        ("工具箱里有一把榔头。", "There is a hammer in the toolbox."),
    ],
    "茁": [
        ("小树在雨里茁壮成长。", "The saplings are growing sturdily in the rain."),
        ("孩子们茁壮地长大了。", "The children have grown up strong and healthy."),
        ("田里的苗长得很茁壮。", "The seedlings in the field are growing sturdily."),
    ],
    "囤": [
        ("仓库里囤着很多粮食。", "A lot of grain is stored in the warehouse."),
        ("他们囤了一些纸巾。", "They stocked up on some tissues."),
        ("不要囤太多东西。", "Do not hoard too many things."),
    ],
    "夯": [
        ("工人用夯把土砸实。", "The workers tamped the earth firm with a rammer."),
        ("我们要夯实基础。", "We need to consolidate the foundation."),
        ("他把木夯放在墙边。", "He put the wooden rammer by the wall."),
    ],
    "瓤": [
        ("西瓜瓤很甜。", "The watermelon flesh is very sweet."),
        ("他把瓜瓤挖出来。", "He scooped out the melon pulp."),
        ("这个橘子的瓤有点酸。", "The flesh of this orange is a bit sour."),
    ],
    "茎": [
        ("这朵花的茎很长。", "The stem of this flower is long."),
        ("芹菜的茎可以吃。", "The stem of celery can be eaten."),
        ("风把花茎吹弯了。", "The wind bent the flower stem."),
    ],
    "酗": [
        ("他酗酒，身体越来越差。", "He drinks too much, and his health is getting worse."),
        ("医生劝他不要酗酒。", "The doctor urged him not to drink excessively."),
        ("酗酒对身体很不好。", "Heavy drinking is very bad for the body."),
    ],
}
