import pygame
import os
import sys
from ..dicts import save_setting
from ..dicts import summon_auido
from ..dicts import summon_auidos
from ..dicts import boost_auidos
from ..dicts import bgm
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 字体 ---#
font = pygame.font.Font(path/'fonts'/'msyh.ttc', 36)

# --- 音效 ---#
from ..dicts import auto_load_sounds
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

# --- 声明背景音乐 ---#
movies_name=None
movies_name=bgm('12_Story1',movies_name) # type: ignore

x,y=save_setting().now_mode[0]#屏幕大小读取逻辑

# --- 存档判定&读取 ---#
auido=True if os.path.exists(path/'data'/'auidos.dat') else False
if not auido:summon_auidos()#如果没有备份，则构建备份
summon_auido()#然后用备份生成数据

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Image_Surface
from ..classes import Font_Surface
from ..classes import Font_Angle_Surface
from ..classes import Key_Surface
from ..classes import Black_Screen

class fundament:#ui界面列表
    dicts={
        'company':Font_Angle_Surface('源公司',(int((x/3)*(0.618)),int((y/4)*0.618)),font,30,
                                     (0,255,255)),
        'company_logo':Image_Surface('company',(int(x / 4 * (1-0.618)),int(y / 4 * (1-0.618)))),
        'render':Font_Surface('警告 \n重新规划将会从头开始!',(x / 4 ,y / 2),font,(255,0,0),False),
        'new':Key_Surface('新的规划',(x / 2 * -1 ,y / 2 - 80),font),
        'game':Key_Surface('推进计划',(x / 2 * -1 ,y / 2),font),
        'setting':Key_Surface('校准模块',(x / 2 * -1 ,y / 2 + 80),font),
        'exit':Key_Surface('暂停计划',(x / 2 * -1 ,y / 2 - 160),font),
        'yes':Key_Surface('重   启',((x / 4) - 150,y / 2 + 80),font,look=False),
        'no':Key_Surface('返   回',((x / 4) + 150,y / 2 + 80),font,look=False),
        'bs':Black_Screen(x,y,tick=255)}
    dicts['bs'].to_witer()#然后是特别处理
    if auido is False:dicts['game']=Key_Surface('推进计划',(x / 2 * -1 ,y / 2),font,key_color=(200,0,0))
    for name,item in dicts.items():item.name=name#重命名

# -- 前置准备 -- #
class Sys_data:
    monse_key=None
    type='common'

def ui(screen,screen_mode,tick):
    mx,my = pygame.mouse.get_pos()#鼠标位置

    monse_key=None#初始化光标指示
    type=Sys_data.type#界面内状态继承

    '''底层'''# width默认为0，是填充的三角形
    pygame.draw.polygon(screen, (255, 215, 0), [(0, 0),(int((x/2)*0.618),0),(0,int((y/2)*0.681))]) 
    pygame.draw.ellipse(screen,(0, 255, 255), (x/2, (y/4)*3, x, y), width=5)   #椭圆

    '''surface'''
    for item in fundament.dicts.values():
        try:
            output=item.display(screen,mx,my)
        except Exception:
            output=item.display(screen)
        if output!=None:monse_key=output

    # --- 事件处理 ---#
    '''基础判定'''
    if Sys_data.monse_key != monse_key and monse_key!=None: #发声模块
        play_se('choose',SOUND_LINES)
    Sys_data.monse_key = monse_key
    
    if tick==60:#选项展开
        fundament.dicts['new'].movtion((x / 4 ,y / 2 - 80),speed=4)
        fundament.dicts['game'].movtion((x / 4 ,y / 2),speed=6)
        fundament.dicts['setting'].movtion((x / 4 ,y / 2 + 80),speed=8)
        fundament.dicts['exit'].movtion((x / 4 ,y / 2 + 160),speed=10)

    '''事件判定'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if monse_key is 'new' and event.button==1:#按下第一个按钮
                play_se('key',SOUND_LINES)
                if auido == True:#存档判定逻辑
                    for command in ['new','game','setting','exit','render','yes','no']:
                        fundament.dicts[command].look=not fundament.dicts[command].look
                else:
                    summon_auido()
                    screen_mode='loading'
            if monse_key is 'game' and event.button==1:#按下第二个按钮
                play_se('key',SOUND_LINES)
                if auido==True:screen_mode='loading'
            if monse_key is 'setting' and event.button==1:#按下第三个按钮
                play_se('key',SOUND_LINES)
                screen_mode='setting'
            if monse_key is 'exit' and event.button==1:#按下第四个按钮
                play_se('key',SOUND_LINES)
                pygame.quit()
                sys.exit()
            if monse_key is 'yes' and event.button==1:#按下yes
                play_se('key',SOUND_LINES)
                summon_auidos()
                summon_auido()
                screen_mode='loading'
            if monse_key is 'no' and event.button==1:#按下no
                play_se('key',SOUND_LINES)
                for command in ['new','game','setting','exit','render','yes','no']:
                    fundament.dicts[command].look=not fundament.dicts[command].look

    Sys_data.type=type#保存
    Sys_data.monse_key=monse_key#存入光标记录

    return screen_mode
