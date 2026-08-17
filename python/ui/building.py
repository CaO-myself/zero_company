import pygame
import sys
from ..dicts import load_image
from ..dicts import save_auido
from ..dicts import load_auido
from ..dicts import save_setting
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 音效 ---#
from ..dicts import bgm
from ..dicts import auto_load_sounds
from ..dicts import boost_auidos
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

# --- 字体 ---#
font_path=path/'fonts'
font = pygame.font.Font(font_path/'msyh.ttc', 36)
font_big = pygame.font.Font(font_path/'msyh.ttc', 44)
font_small = pygame.font.Font(font_path/'msyh.ttc', 28)

# --- 读取各类数据 ---#
player,build,thing=save_auido()
x,y=save_setting().now_mode[0]

# --- 声明背景音乐 ---#
movies_name=None
movies_name=bgm('07_Neutral3',movies_name) # type: ignore

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Black_Ground as bg
from ..classes import Black_Screen as bs
from ..classes import Key_Surface
from ..classes import Image_Surface
from ..classes import Font_Surface

## ---# 定义类&常量 #--- ##
past_name=['comp', 're', 'item','health']
past_text={'comp':'您要将异想体安置在这里吗？','re':'嗯，这么做也好...',
           'item':'...我一定要说些什么吗？','health':'这样也算是添加了新的朋友了呢'}
past_name={'comp':'协调部','re':'循环部',
           'item':'整体部','health':'自生部'}
past_level={'comp':len(build['comp']),'re':len(build['re']),
           'item':len(build['item']),'health':len(build['health'])}
past_master={'comp':'凌若','re':'露姆',
           'item':'紫迟','health':'希尔雅'}
past_item={item:load_image(f'{item}/common.png',height=500) for item in past_name}

class cut:#提示框
    def __init__(self):
        self.item=pygame.Surface((x,y/5))
        self.item.fill((0,0,0))
        self.rect=self.item.get_rect()
        self.rect.center=(x/2,(y/5)*4)
        self.look=False
 
    def define(self,point,spacing=5):
        self.text=[]#取得关键数据&制成文本内容
        text=[past_text[point],past_name[point],past_level[point],past_master[point]]
        sum_text=f'“{text[0]}”\n部门名称:{text[1]}\n建设等级:{text[2]}\n部门负责人:{text[3]}'
        text_line=sum_text.split('\n')#分割
        y=self.rect.y#拷贝y坐标数值
        for text in text_line:
            self.text.append(Font_Surface(text,(self.rect.centerx,y),font))
            y+=font.get_height()+spacing#坐标递增
        
        self.human=past_item[point]#角色定义
        self.human_rect=self.human.get_rect()
        self.human_rect.center=(x/7,(y/5)*3)
        
    def display(self,screen):
        if self.look:
            screen.blit(self.item,self.rect)#显示主体
            for item in self.text:#历遍显示各条信息
                screen.blit(item.item,item.rect)
            screen.blit(self.human,self.human_rect)#显示对应角色

class past_image():
    def __init__(self,image,rect,look=False):
        self.item=load_image(f"{image}.png")
        self.unitem=load_image(f"un{image}.png")
        self.rect=self.item.get_rect()
        self.rect.center=rect
        self.look=look

    def display(self,screen,mx,my):#当point指向自己或者被鼠标悬挂时，高亮显示
        self.look = (system.point == self.name) or self.rect.collidepoint(mx, my)
        screen.blit(self.unitem,self.rect)
        if self.look:screen.blit(self.item, self.rect)
        if self.rect.collidepoint(mx, my):return self.name

class fundament:#元素(轨道)
    dicts={ 'text':Font_Surface('部门建设',(x/2,y/9),font_big),
            'round':Image_Surface('round',(x/2,y/2),True),
            'smoud_round':Image_Surface('smoud_round',(x/2,y/2),True),
            'comp':past_image('comp_logo',(x/2,y/2-150)),
            're':past_image('re_logo',(x/2,y/2+150)),
            'item':past_image('item_logo',(x/2+150,y/2)),
            'health':past_image('health_logo',(x/2-150,y/2)),'cut':cut(),
            'yes':Key_Surface('    确认    ',(x*7/8,y*3/4),font,look=False),
            'no':Key_Surface('    取消    ',(x*7/8,y*3/4+100),font,look=False),
            'bs':bs(x,y,tick=255)}
    for name,item in dicts.items():item.name=name#重命名机制
    dicts['bs'].to_witer()#初始命令:亮屏
    for common in past_name:#默认高亮判定
        if build[common]!=[]:dicts[common].look=True
    
    def display(screen,mx,my):
        output=None
        for index,item in fundament.dicts.items():
            input=None#检测初始化
            try:
                input=item.display(screen,mx,my)
            except Exception:
                input=item.display(screen)
            if input!=None:output=input#判断是否有反馈
        return output

# -- 前置准备 -- #
class system:
    monse_key=None
    point=None

def ui(screen,screen_mode):
    mx,my = pygame.mouse.get_pos()#定位鼠标位置 用于碰撞判定

    monse_key=None#初始化光标指示

    '''元素'''
    monse_key=fundament.display(screen,mx,my)

    # --- 事件处理 ---#
    '''基础判定'''
    if system.monse_key != monse_key and monse_key!=None: #发声模块
        #前段判定光标状态改变，后段判断从无对象到有对象
        play_se('choose',SOUND_LINES)#后续存入monse_key
    
    if monse_key in past_name: #当光标有指向时  修改文本内容&显示
        fundament.dicts['cut'].define(monse_key)
        fundament.dicts['cut'].look=True
        if system.point in past_name:
            if len(build[system.point])<4:fundament.dicts['yes'].look=True
            fundament.dicts['no'].look=True
    elif system.point in past_name:#无指示,但有缓存时
        fundament.dicts['cut'].define(system.point)
        fundament.dicts['cut'].look=True
        if len(build[system.point])<4:fundament.dicts['yes'].look=True#后续会出现第五项
        fundament.dicts['no'].look=True
    else:#无任何选中条件,自动收起
        fundament.dicts['cut'].look=False
        fundament.dicts['yes'].look=False
        fundament.dicts['no'].look=False
        
    '''事件判定'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:#按键&按下类事件判定
            if monse_key is 'yes' and event.button==1:#按下yes,添加所选择的异想体的名称
                play_se('key',SOUND_LINES)#发声
                build[system.point].append(thing[len(thing)-1])#添加
                load_auido(player,build,thing)#载入
                boost_auidos()#备份
                screen_mode='loading'#跳转

            elif monse_key is 'no' and event.button==1:#按下no
                play_se('key',SOUND_LINES)
                system.point=None

            if monse_key in past_name and event.button==1:#对象点击逻辑
                play_se('key',SOUND_LINES)#锁定对象名称
                system.point=fundament.dicts[monse_key].name#存入point

    system.monse_key=monse_key#存入鼠标状态

    return screen_mode
