import pygame
import dill
import pygame
from pathlib import Path

pygame.init()#创建&初始化pygame
pygame.mixer.init()#初始化混音器
path=Path(__file__).resolve().parent.parent#获取主脚本所在的文件夹的绝对路径

'''读写&生成setting'''
# --- 读取设置 ---#
SAVE_SETTING =path/'data'/'setting.dat'
def save_setting(save_setting=SAVE_SETTING):
    try:#正常读取
        with open(save_setting, 'rb') as f: # 注意是二进制读取 'rb'
            data_setting = dill.load(f)
        #print("游戏读取成功！")

    except Exception:#读取失败后的快捷读取
        info = pygame.display.Info()#屏幕size的读取
        width = info.current_w
        height = info.current_h
        
        class data:#建立data
            common_mode=(1250,650),0
            all_mode=(width,height),pygame.FULLSCREEN
            now_mode=common_mode

        with open(save_setting, 'wb') as f: # 注意是二进制写入 'wb'
            dill.dump(data, f)#载入class
            #print("游戏保存成功！")

        with open(save_setting, 'rb') as f: # 注意是二进制读取 'rb'
            data_setting = dill.load(f)
        #print("游戏读取成功！")
    return data_setting

#---载入设置数据---#
def load_setting(setting,save_setting=SAVE_SETTING):
    with open(save_setting, 'wb') as f: # 注意是二进制写入 'wb'
        dill.dump(setting, f)#载入class 

'''批量加载音效的函数'''
sound_path=path/'movies'
def auto_load_sounds(sound_lines, root=sound_path):
    library = {}
    for name in sound_lines:library[name] = pygame.mixer.Sound(root/f"{name}.ogg")
    return library
def play_se(name,sound_library):#sound使用
        sound_library[name].play()
        # play_se('laser',SOUNDLINES) # 调用播放

# --- 声明背景音乐 ---#
movies_path=path/'movies'
def bgm(movies,movies_name=None,size=0.1,path=movies_path):
    if movies!=movies_name:#如果输入歌名和本来歌名不一样
        movies_path=path/f'{movies}.wav'#构造路径
        pygame.mixer.music.load(movies_path) # 加载音乐实例
        pygame.mixer.music.set_volume(size) #设置音量默认设置为 10%
        pygame.mixer.music.play(loops=-1, start=0.0)#播放
        #参数loops=-1表示无限循环播放;参数0.0表示从头到尾播放
    return movies#反馈载入的bgm名称

#---鼠标渲染---#    
def monse(screen,monse_image):
    mx,my = pygame.mouse.get_pos()
    screen.blit(monse_image, (mx, my))

#--- 水印处理 --- #
font=pygame.font.Font(path/'fonts'/'msyh.ttc',13)
watermark_item=(font.render('本游戏仅供学习测试，严禁商用',True,(255,255,255)))
watermark_item.set_alpha(100)

def watermark(screen):
    y=screen.get_height()
    rect=watermark_item.get_rect(bottomleft=(5,y-5))
    screen.blit(watermark_item,rect)

# --- 图片加载函数 --- #    自动在images根目下寻找  &缩放逻辑
image_path=path/'images'
def load_image(filename,width=None,height=None,root=image_path):
    """通用的图片加载函数,需要自带图片后缀"""
    # 路径拼接在images下的图片,自动在images根目下寻找
    file_path=root/filename
    try:# 尝试加载
        image=pygame.image.load(file_path).convert_alpha()#采用alpha通道,拥有透明度
        if width is not None or height is not None:# 缩放逻辑...
            original_width, original_height = image.get_size()

            if width is not None and height is not None:# 同时指定宽高，直接缩放（允许拉伸/压缩）
                new_size = (width, height)

            elif width is not None:# 仅指定宽度，按原比例计算高度
                new_height = max(1, round(width * original_height / original_width))
                new_size = (width, new_height)

            else:# 仅指定高度，按原比例计算宽度
                new_width = max(1, round(height * original_width / original_height))
                new_size = (new_width, height)

            image = pygame.transform.smoothscale(image, new_size)
        return image

    except pygame.error as e:
        print(f"无法加载图片 {filename}: {e}")
        print("正在生成备用占位图...")
        # 直接在内存中创建一个纯色表面作为占位符
        fallback_surface = pygame.Surface((50, 50)) # 创建一个表面
        fallback_surface.fill((255, 0, 0)) #填充为红色
        # 如果需要 convert_alpha，必须确保 display 已经初始化
        # 只要过了 pygame.display.set_mode 这一步，这里就是安全的
        return fallback_surface.convert_alpha() 

# --- 背景加载函数 --- #    自动在images根目下寻找  &自动铺满逻辑
def load_bg(filename,x,y,root=image_path):
    """通用的图片加载函数"""
    file_path = root/filename# 路径拼接在images下的图片,自动在images根目下寻找
    image = pygame.image.load(file_path)# 自动铺满逻辑
    image = pygame.transform.scale(image,(x,y))
    return image

paths =path/'data'/'auido.dat'
pathes=path/'data'/'auidos.dat'#主数据是被即时调用的

#---载入存档数据---#
def load_auido(player=None,build=None,thing=None,path=paths):#不存就是不变
    new_data=[player,build,thing]#构建list

    if not player or not build or thing==None:#非正常载入(部分载入)
        old_data=list(save_auido())#当前存档数据
        for i in range(3):
            if new_data[i]==None:new_data[i]=old_data[i]#如果新数据是None就载入旧数据
    #然后继续载入
    with open(path,'wb') as f: # 注意是二进制写入 'wb'
        for index in range(3):dill.dump(new_data[index],f)#载入
                
#---读取存档数据---#
def save_auido(path=paths):
    with open(path,'rb') as f:#注意是二进制读取 'rb'
        data_player = dill.load(f)
        data_build = dill.load(f)
        data_thing = dill.load(f)
    return data_player,data_build,data_thing

# --- 生成备份存档 ---#
def summon_auidos():
    class player:
        day=0#已完成的天数
        energy=0#所拥有的能量点数
        main=0#主线进度
        information=None#用于信息表达
    #字典嵌套列表的格式,列表的每一项都是字典，用于存储数据
    build={'comp':[],'re':[],'item':[],'health':[]}
    thing=[]#持有的异想体名称
    load_auido(player,build,thing,pathes)#载入备份

# --- 依赖备份生成存档 ---#
def summon_auido():
    data_player,data_build,data_thing=save_auido(pathes)#读取备份
    load_auido(data_player,data_build,data_thing)#载入存档

# --- 依赖存档更新备份 ---#
def boost_auidos():#一般在通关&调整资源时才需要使用
    data_player,data_build,data_thing=save_auido()#读取存档
    load_auido(data_player,data_build,data_thing,pathes)#载入备份
    