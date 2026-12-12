"""第32–38篇图文的文字卡片（1080x1440）。用法：python3 工具/make_cards.py
输出到 笔记配图/32-38/，文件名 = 卡片编号.jpg。"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '笔记配图', '32-38')
SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANSB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
W, H = 1080, 1440
SEA = dict(bg=(244, 239, 230), ink=(31, 58, 80), accent=(30, 110, 140), sub=(90, 100, 110))
FEST = dict(bg=(250, 240, 228), ink=(120, 28, 24), accent=(178, 58, 46), sub=(110, 80, 60))


def f(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    lines, cur = [], ''
    for ch in text:
        if draw.textlength(cur + ch, font=font) > width:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def cover(name, photo, title, sub, pal):
    im = Image.open(os.path.join(ROOT, photo)).convert('RGB')
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    shade = Image.new('L', (1, H))
    for y in range(H):
        shade.putpixel((0, y), int(max(0, (y - H * 0.45) / (H * 0.55)) * 225))
    im = Image.composite(Image.new('RGB', (W, H), (15, 20, 25)), im, shade.resize((W, H)))
    d = ImageDraw.Draw(im)
    ft = f(SERIF, 104)
    lines = title.split('\n')
    y = H - 140 - len(lines) * 130 - 70
    for ln in lines:
        d.text(((W - d.textlength(ln, font=ft)) / 2, y), ln, font=ft, fill=(255, 248, 235))
        y += 130
    fs = f(SANS, 40)
    d.text(((W - d.textlength(sub, font=fs)) / 2, y + 20), sub, font=fs, fill=(235, 225, 205))
    im.save(os.path.join(OUT, name + '.jpg'), quality=90)


def text_cover(name, kicker, title, sub):
    """没有合适实拍图的节日封面：红底大字，像年画/春联。"""
    red, gold, cream = (168, 32, 28), (236, 196, 120), (255, 244, 228)
    im = Image.new('RGB', (W, H), red)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 40, W - 40, H - 40), outline=gold, width=6)
    d.rectangle((60, 60, W - 60, H - 60), outline=gold, width=2)
    fk = f(SANSB, 48)
    d.rounded_rectangle(((W - d.textlength(kicker, font=fk)) / 2 - 36, 230, (W + d.textlength(kicker, font=fk)) / 2 + 36, 316), 43, fill=gold)
    d.text(((W - d.textlength(kicker, font=fk)) / 2, 242), kicker, font=fk, fill=red)
    ft = f(SERIF, 132)
    lines = title.split('\n')
    y = (H - len(lines) * 170) // 2 + 20
    for ln in lines:
        d.text(((W - d.textlength(ln, font=ft)) / 2, y), ln, font=ft, fill=cream)
        y += 170
    fs = f(SANS, 46)
    d.text(((W - d.textlength(sub, font=fs)) / 2, H - 300), sub, font=fs, fill=gold)
    im.save(os.path.join(OUT, name + '.jpg'), quality=90)


def card(name, head, rows, pal, foot='福州 · 琅岐岛'):
    """rows: list of (label, text)；label 为空则整行正文。"""
    im = Image.new('RGB', (W, H), pal['bg'])
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 26), fill=pal['accent'])
    fh = f(SERIF, 88)
    fl, fb = f(SANSB, 46), f(SANS, 46)
    # 先量高度，让内容在卡片里上下居中
    total = len(head.split('\n')) * 112 + 90
    for label, text in rows:
        total += (94 if label else 0) + len(wrap(d, text, fb, W - 200)) * 64 + 34
    y = max(110, (H - 60 - total) // 2)
    for ln in head.split('\n'):
        d.text((90, y), ln, font=fh, fill=pal['ink'])
        y += 112
    d.line((90, y + 24, 300, y + 24), fill=pal['accent'], width=7)
    y += 90
    for label, text in rows:
        if label:
            d.rounded_rectangle((90, y, 90 + d.textlength(label, font=fl) + 44, y + 74), 14, fill=pal['accent'])
            d.text((112, y + 10), label, font=fl, fill=(255, 255, 255))
            y += 94
        for ln in wrap(d, text, fb, W - 200):
            d.text((100, y), ln, font=fb, fill=pal['sub'] if not label else pal['ink'])
            y += 64
        y += 34
    ff = f(SANS, 34)
    d.text((90, H - 90), foot, font=ff, fill=pal['sub'])
    assert y < H - 110, f'{name} 内容太长：{y}'
    im.save(os.path.join(OUT, name + '.jpg'), quality=90)


def main():
    os.makedirs(OUT, exist_ok=True)
    # 32 渔港
    cover('32_1_封面', '周边/码头/周边_码头_02.jpg', '福州冬天去渔港\n这张清单直接抄', '琅岐闽江渔港码头 · 年货海鲜', SEA)
    card('32_2_清单', '冬天码头\n能买到什么', [
        ('螃蟹', '青蟹、梭子蟹，还有琅岐特产红蟳'),
        ('贝类', '蛏子、花蛤，还有海蛎'),
        ('鱼虾', '黄鱼、带鱼、鲳鱼，还有虾'),
        ('几点去', '傍晚 5 点到 8 点主高峰，渔船回港卸货最新鲜；早上 5 点半到 8 点零星上岸'),
    ], SEA)
    card('32_3_避雷', '去之前\n先知道这几点', [
        ('', '1. 没有固定开门时间，跟着潮汐和渔期走'),
        ('', '2. 渔民上岸直接摆摊，零售，不收入场费'),
        ('', '3. 带个袋子和零钱更方便'),
        ('', '4. 想挑品类最全的，就傍晚去'),
    ], SEA)
    # 33 小寒日出
    cover('33_1_封面', '周边/景点/周边_景点_24_白云寺_2.jpg', '小寒看日出\n白云山 vs 门口沙滩', '这几天琅岐日出约 6:50 前后', SEA)
    card('33_2_对比', '两个地方\n怎么选', [
        ('门口沙滩', '出门就是，不用开车；太阳直接从海面出来。适合带娃、带爸妈'),
        ('白云山', '度假村开车约 20 分钟，天没亮也能开到观日台附近；站得高，海和岛都收进来'),
        ('都要带', '帽子、围巾、挡风外套。阴天就安心回去睡觉'),
    ], SEA)
    # 34 春节包栋
    cover('34_1_封面', '兰楼菊花阁/客厅公区/兰楼菊花阁_客厅公区_25.jpg', '过年回老家住不下？\n一家人包一栋', '海边别墅 · 一大家子过个松快年', FEST)
    card('34_2_提醒', '一大家子过年\n先知道这几点', [
        ('住得下', '一栋能住下十几口人；三栋一楼都有卧室，爸妈不用爬楼'),
        ('年夜饭', '包栋可以用厨房，自己做一桌'),
        ('吃饭', '岛上和度假村饭店大多除夕到初三左右关门，这几天提前备好'),
        ('去哪玩', '正月初十长乐厚福村游神，开车约 30 分钟'),
    ], FEST)
    # 35 腊八年俗时间表
    text_cover('35_1_封面', '腊八 · 1月15日', '福州人的年\n有多长？', '一张时间表：从腊八过到正月廿九')
    card('35_2_腊月', '腊月', [
        ('腊八 · 1月15日', '喝碗腊八粥，开始备年货'),
        ('廿四 · 1月31日', '福州小年，祭灶，吃灶糖灶饼'),
        ('除夕 · 2月5日', '一家人团圆（今年腊月 29 天，廿九就是除夕）'),
    ], FEST, foot='老习俗各家讲究不同，以当地为准')
    card('35_3_正月', '正月', [
        ('初十 · 2月15日', '长乐潭头厚福村游神'),
        ('十五 · 2月20日', '元宵'),
        ('廿六 · 3月3日', '厚福村第二场游神'),
        ('廿九 · 3月6日', '拗九节，福州的「孝顺节」，给长辈送拗九粥'),
    ], FEST, foot='老习俗各家讲究不同，以当地为准')
    # 36 大寒赶海
    cover('36_1_封面', '周边/海景/周边_海景_17.jpg', '大寒带娃去赶海？\n冬天也能玩', '退潮后，门口海滩', SEA)
    card('36_2_清单', '冬天赶海\n装备清单', [
        ('能找到', '小螃蟹、小螺、贝壳'),
        ('要带', '小桶、小铲子、雨靴或防水鞋、挡风外套和帽子'),
        ('一定带', '一套换洗衣服（一定会弄湿）'),
        ('注意', '看潮汐，退潮了再去，涨潮前回来；冷了回屋开暖风'),
    ], SEA)
    # 37 游神时间表
    text_cover('37_1_封面', '2027 · 福州长乐', '厚福游神\n时间表来了', '正月初十 2/15 · 正月廿六 3/3')
    card('37_2_时间表', '两场游神\n记下来', [
        ('第一场', '正月初十 · 2月15日（周一）'),
        ('第二场', '正月廿六 · 3月3日（周三），人少一些'),
        ('当天节奏', '往年 9 点左右各村队伍在英武庙前聚集，11 点半左右主神出境，热闹到深夜'),
    ], FEST, foot='具体安排以村里为准，出发前再打听')
    card('37_3_怎么去', '怎么去\n怎么看', [
        ('路线', '龙鼓度假村开车约 22 公里，约 30 分钟'),
        ('看请神', '最好 9 点前到英武庙附近'),
        ('停车', '人多车多，车停外围再走进去'),
        ('住', '头一天住海边，第二天一早出发'),
    ], FEST)
    # 38 小年
    text_cover('38_1_封面', '腊月廿四 · 1月31日', '福州小年\n为什么是廿四？', '官三、民四、船家五')
    card('38_2_官三民四', '官三、民四\n船家五', [
        ('官家', '腊月廿三祭灶'),
        ('百姓', '腊月廿四祭灶，福州小年就落在这天'),
        ('水上人家', '腊月廿五'),
    ], FEST, foot='据《福州民俗文化述略》，福州晚报 2025')
    card('38_3_老习俗', '小年的\n老讲究', [
        ('灶糖灶饼', '祭灶供品，现在改叫年糖年饼，是福州年货之一'),
        ('送年', '女婿给岳家送年糕、猪蹄、福橘、鲢鱼四色'),
        ('年糕斗大', '送的年糕要比岳家的大'),
        ('回礼', '灶糖、灶饼，还有给孩子戴的花脸壳'),
    ], FEST, foot='老习俗各家讲究不同，现在很多已简化')


if __name__ == '__main__':
    main()
