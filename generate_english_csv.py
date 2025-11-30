import random
import csv

def main():
    filename = "KO-Games/english_questions.csv"
    SUBJECT = 'english.word'
    
    # ~200 Words Data Source
    DATA = {
        'low': [
            ('Apple', '苹果'), ('Banana', '香蕉'), ('Cat', '猫'), ('Dog', '狗'), 
            ('Elephant', '大象'), ('Fish', '鱼'), ('Girl', '女孩'), ('Boy', '男孩'),
            ('Hello', '你好'), ('Book', '书'), ('Pen', '钢笔'), ('Red', '红色'),
            ('Blue', '蓝色'), ('Green', '绿色'), ('One', '一'), ('Two', '二'),
            ('Three', '三'), ('Water', '水'), ('Milk', '牛奶'), ('Egg', '鸡蛋'),
            ('Bird', '鸟'), ('Tiger', '老虎'), ('Lion', '老虎'), ('Monkey', '猴子'),
            ('Panda', '熊猫'), ('Bear', '熊'), ('Snake', '蛇'), ('Rabbit', '兔子'),
            ('Duck', '鸭子'), ('Pig', '猪'), ('Cow', '牛'), ('Sheep', '羊'),
            ('Horse', '马'), ('Rice', '米饭'), ('Noodles', '面条'), ('Bread', '面包'),
            ('Cake', '蛋糕'), ('Candy', '糖果'), ('Juice', '果汁'), ('Tea', '茶'),
            ('Dad', '爸爸'), ('Mom', '妈妈'), ('Sister', '姐姐/妹妹'), ('Brother', '哥哥/弟弟'),
            ('Grandpa', '爷爷/外公'), ('Grandma', '奶奶/外婆'), ('School', '学校'), ('Teacher', '老师'),
            ('Student', '学生'), ('Bus', '公交车'), ('Car', '汽车'), ('Bike', '自行车'),
            ('Sun', '太阳'), ('Moon', '月亮'), ('Star', '星星'), ('Sky', '天空'),
            ('Hand', '手'), ('Foot', '脚'), ('Eye', '眼睛'), ('Nose', '鼻子'),
            ('Mouth', '嘴巴'), ('Ear', '耳朵'), ('Face', '脸'), ('Head', '头')
        ],
        'mid': [
            ('Run', '跑'), ('Jump', '跳'), ('Walk', '走'), ('Swim', '游泳'),
            ('Sing', '唱歌'), ('Dance', '跳舞'), ('Read', '阅读'), ('Write', '写'),
            ('Listen', '听'), ('Speak', '说'), ('Eat', '吃'), ('Drink', '喝'),
            ('Sleep', '睡觉'), ('Play', '玩'), ('Happy', '快乐'), ('Sad', '伤心'),
            ('Angry', '生气'), ('Tired', '累'), ('Hungry', '饿'), ('Thirsty', '渴'),
            ('Big', '大'), ('Small', '小'), ('Long', '长'), ('Short', '短/矮'),
            ('Tall', '高'), ('Fat', '胖'), ('Thin', '瘦'), ('Fast', '快'),
            ('Slow', '慢'), ('Hot', '热'), ('Cold', '冷'), ('Warm', '暖和'),
            ('Cool', '凉爽'), ('Good', '好'), ('Bad', '坏'), ('Beautiful', '美丽'),
            ('Ugly', '丑陋'), ('New', '新'), ('Old', '旧/老'), ('Young', '年轻'),
            ('Table', '桌子'), ('Chair', '椅子'), ('Bed', '床'), ('Door', '门'),
            ('Window', '窗户'), ('Computer', '电脑'), ('Phone', '手机'), ('Watch', '手表'),
            ('Clock', '时钟'), ('Bag', '包'), ('Shoes', '鞋子'), ('Socks', '袜子'),
            ('Coat', '外套'), ('Shirt', '衬衫'), ('Pants', '裤子'), ('Hat', '帽子'),
            ('House', '房子'), ('Park', '公园'), ('Zoo', '动物园'), ('Shop', '商店'),
            ('Hospital', '医院'), ('Doctor', '医生'), ('Nurse', '护士'), ('Police', '警察'),
            ('Fireman', '消防员'), ('Driver', '司机'), ('Cook', '厨师'), ('Farmer', '农民')
        ],
        'high': [
            ('Adventure', '冒险'), ('Biology', '生物'), ('Chemistry', '化学'), ('Dangerous', '危险的'),
            ('Education', '教育'), ('Furniture', '家具'), ('Geography', '地理'), ('History', '历史'),
            ('Important', '重要的'), ('Journey', '旅程'), ('Knowledge', '知识'), ('Language', '语言'),
            ('Medicine', '药物'), ('Nature', '自然'), ('Ocean', '海洋'), ('Pollution', '污染'),
            ('Question', '问题'), ('Remember', '记得'), ('Scientist', '科学家'), ('Technology', '科技'),
            ('University', '大学'), ('Vacation', '假期'), ('Weather', '天气'), ('Xylophone', '木琴'),
            ('Yesterday', '昨天'), ('Tomorrow', '明天'), ('Calendar', '日历'), ('Season', '季节'),
            ('Spring', '春天'), ('Summer', '夏天'), ('Autumn', '秋天'), ('Winter', '冬天'),
            ('January', '一月'), ('February', '二月'), ('August', '八月'), ('December', '十二月'),
            ('Monday', '星期一'), ('Friday', '星期五'), ('Sunday', '星期日'), ('Holiday', '节日'),
            ('Celebrate', '庆祝'), ('Delicious', '美味的'), ('Expensive', '昂贵的'), ('Favorite', '最喜欢的'),
            ('Generous', '慷慨的'), ('Healthy', '健康的'), ('Intelligent', '聪明的'), ('Jealous', '嫉妒的'),
            ('Kindness', '善良'), ('Lazy', '懒惰的'), ('Mysterious', '神秘的'), ('Nervous', '紧张的'),
            ('Opposite', '相反的'), ('Polite', '有礼貌的'), ('Quiet', '安静的'), ('Responsible', '负责任的'),
            ('Successful', '成功的'), ('Tradition', '传统'), ('Umbrella', '雨伞'), ('Vegetable', '蔬菜'),
            ('Waterfall', '瀑布'), ('Excited', '兴奋的'), ('Surprised', '惊讶的'), ('Relaxed', '放松的'),
            ('Confident', '自信的'), ('Creative', '有创意的'), ('Curious', '好奇的'), ('Friendly', '友好的')
        ]
    }

    # Target counts
    total_needed = 1000
    
    questions_cache = []

    # Helper to pick distractors
    def get_distractors(correct_val, source_list, is_zh_answer):
        # correct_val is the answer string
        # source_list is list of (en, zh) tuples
        opts = {correct_val}
        while len(opts) < 4:
            item = random.choice(source_list)
            val = item[1] if is_zh_answer else item[0]
            if val != correct_val:
                opts.add(val)
        return list(opts)

    # Generate loop
    # Strategy: Iterate through words, generate types (En->Zh, Zh->En)
    # Repeat until 1000 reached
    
    while len(questions_cache) < total_needed:
        for diff in ['low', 'mid', 'high']:
            word_list = DATA[diff]
            for en, zh in word_list:
                if len(questions_cache) >= total_needed: break
                
                # 50% chance for En->Zh, 50% for Zh->En
                q_type = random.random()
                
                if q_type < 0.5:
                    # En -> Zh
                    q_text = f"'{en}' 的中文意思是？"
                    ans = zh
                    opts = get_distractors(ans, word_list, True)
                else:
                    # Zh -> En
                    q_text = f"'{zh}' in English is?"
                    ans = en
                    opts = get_distractors(ans, word_list, False)
                
                # Remove correct answer from distractors list for CSV format (o1, o2, o3)
                distractors = [o for o in opts if o != ans]
                # Ensure we have 3
                random.shuffle(distractors)
                distractors = distractors[:3]
                
                line = f"{SUBJECT},{diff},{q_text},{ans},{distractors[0]},{distractors[1]},{distractors[2]}"
                questions_cache.append(line)

    # Shuffle lines so difficulty is mixed in the file (though imports handle it)
    random.shuffle(questions_cache)

    with open(filename, 'w', encoding='utf-8') as f:
        f.write("Subject,Difficulty,Question,Answer,Opt1,Opt2,Opt3\n")
        for line in questions_cache:
            f.write(line + '\n')
            
    print(f"Generated {len(questions_cache)} english questions into {filename}")

if __name__ == "__main__":
    main()
