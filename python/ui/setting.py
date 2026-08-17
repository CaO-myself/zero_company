import pygame
import sys
from .. import dicts
from ..dicts import save_setting
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 字体 ---#
font_path=path/'fonts'
font = pygame.font.Font(font_path/'msyh.ttc', 36)

# --- 音效 ---#
from ..dicts import auto_load_sounds
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

#屏幕大小读取逻辑
x,y=save_setting().now_mode[0]

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Key_Surface

class data:
    setting=dicts.save_setting()#读取当前setting的数据
    monse_key=None

class Render:
    def __init__(self,data=data.setting):
        self.text=font.render("窗口化",True,(0,0,0))
        self.rect=self.text.get_rect()
        self.rect.center=(x/2,y/2)
        self.key = pygame.Surface((200, 50))
        self.key.fill((255,0,0))
        if data.now_mode==data.common_mode:self.key.fill((0,100,100))
        self.key_rect=self.key.get_rect()
        self.key_rect.center=(x/2,y/2)
        self.look=True

    def display(self,screen,mx,my):
        if self.look:
            if self.rect.collidepoint(mx, my):
                screen.blit(self.key,self.key_rect)
                screen.blit(self.text,self.rect)
                return self.name
            else:screen.blit(self.text,self.rect)

class fundament:#元素(轨道)
    dicts={'exit':Key_Surface('保存&退出',(x/2,y*8/9),font,color=(0,0,0),key_color=(255,0,0)),
           'mode':Render()}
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

def ui(screen,screen_mode):
    mx,my = pygame.mouse.get_pos()#鼠标位置
    monse_key=None#初始化光标指示

    '''元素'''
    monse_key=fundament.display(screen,mx,my)

    # --- 事件处理 ---#
    '''基础判定'''
    if data.monse_key != monse_key and monse_key!=None: #发声模块
        #前段判定光标状态改变，后段判断从无对象到有对象
        play_se('choose',SOUND_LINES)#后续存入monse_key

    '''事件判定'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if monse_key is 'exit' and event.button==1:#按下退出
                play_se('key',SOUND_LINES)
                dicts.load_setting(data.setting)#存入setting
                screen = pygame.display.set_mode(*data.setting.now_mode)#应用设置
                screen_mode='main'

            if monse_key is 'mode' and event.button==1:#按下窗口化
                play_se('key',SOUND_LINES)
                if data.setting.now_mode==data.setting.all_mode:#修改逻辑
                    data.setting.now_mode=data.setting.common_mode
                    fundament.dicts['mode'].key.fill((0,100,100))
                else:
                    data.setting.now_mode=data.setting.all_mode
                    fundament.dicts['mode'].key.fill((255,0,0))
                
    data.monse_key=monse_key#存入鼠标指示
    return screen_mode
