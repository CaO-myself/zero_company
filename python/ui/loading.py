import pygame
import sys
import os
from ..dicts import save_auido
from ..dicts import save_setting
from ..dicts import summon_auido
from ..dicts import load_auido
from ..dicts import boost_auidos
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 字体 ---#
font_path=path/'fonts'
font = pygame.font.Font(font_path/'msyh.ttc', 36)
font_big = pygame.font.Font(font_path/'msyh.ttc', 40)
font_small = pygame.font.Font(font_path/'msyh.ttc', 28)

# --- 音效 ---#
from ..dicts import auto_load_sounds
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

# --- 声明背景音乐 ---#
pygame.mixer.music.stop()

# --- 正式读取各类数据 ---#
x,y=save_setting().now_mode[0]#屏幕大小读取逻辑
player,build,thing=save_auido()

# --- 存档判定&读取 ---#
if os.path.exists(path/'data'/'auido.dat'):auido_text='加载中'
else:
    auido_text='创建存档中'
    summon_auido()
if player.day==0:auido_text='创建存档中'

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Font_Surface

class Sys_data:
    monse_key=None

class fundament:#元素(轨道)
    dicts={'render':Font_Surface(auido_text,(x/2,y/2),font=font_big)}
    for name,item in dicts.items():item.name=name#重命名机制
    
    def display(screen,mx,my):
        output=None
        for item in fundament.dicts.values():
            input=None#检测初始化
            try:
                input=item.display(screen,mx,my)
            except Exception:
                input=item.display(screen)
            if input!=None:output=input#判断是否有反馈
        return output

def ui(screen,screen_mode,tick):
    mx,my = pygame.mouse.get_pos()#定位鼠标位置
    monse_key=None#初始化光标指示

    '''元素'''
    monse_key=fundament.display(screen,mx,my)
    
    # --- 事件处理 ---#
    '''基础判定'''
    if Sys_data.monse_key != monse_key and monse_key!=None: #发声模块
        #前段判定光标状态改变，后段判断从无对象到有对象
        play_se('choose',SOUND_LINES)#后续存入monse_key

    if tick>=150:#切换界面
        if player.day==0:screen_mode='text'#当是新手教程时，播放主线

        #当异想体不足时，补充异想体(后续会返回这个界面)
        elif player.day>len(thing):screen_mode='choose'

        elif len(thing)==1 and player.main!=1:
            player.main=1#当异想体数目达到1后，直接将天数改为1
            screen_mode='text'#满足条件之后时，播放对应主线

        elif len(thing)==16 and player.main!=16:
            player.main=16#当异想体数目达到16后，直接将天数改为16
            screen_mode='text'#当异想体数目达到16后，播放上层最终剧情

        elif player.day==16 and len(thing)==16:#存档处于核心抑制阶段
            number=0
            for past in ['comp','re','item','health']:
                if len(build[past])>=5:number+=1
            if number>=4:screen_mode='text'#达成所有部门完成核心抑制(反复播放)
            else:screen_mode='work'#否则直接送到work界面
        else:screen_mode='work'#否则直接送到work界面
        
        load_auido(player,build,thing)#完成界面选定之后保存天数
        boost_auidos()#保存存档数据&备份

    # --- render字符渲染 --- #
    if tick%30 <= 10 :
        fundament.dicts={'render':Font_Surface(f"{auido_text}.",(x/2,y/2),font=font_big)}
    elif tick%30 > 10 and tick%30 <20 :
        fundament.dicts={'render':Font_Surface(f"{auido_text}..",(x/2,y/2),font=font_big)}
    else:
        fundament.dicts={'render':Font_Surface(f"{auido_text}...",(x/2,y/2),font=font_big)}

    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:#其他逻辑判定
            pass

    Sys_data.monse_key=monse_key
    return screen_mode
