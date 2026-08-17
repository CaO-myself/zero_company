import pygame
import sys
from ..dicts import save_auido
from ..dicts import save_setting
from ..dicts import bgm
import xml.etree.ElementTree as ET
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 字体 ---#
font_path=path/'fonts'
font = pygame.font.Font(font_path/'msyh.ttc', 36)
font_big = pygame.font.Font(font_path/'msyh.ttc', 40)
font_small = pygame.font.Font(font_path/'msyh.ttc', 32)

# --- 音效 ---#
from ..dicts import auto_load_sounds
from ..dicts import load_auido
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

# --- 正式读取各类数据 ---#
player,build,thing=save_auido()#存档数据
x,y=save_setting().now_mode[0]#屏幕大小数据

###---# 初始调用 #---###

def main():#如果是第一天则读取frist.xml,否则查看是否为结局,然后读取对应的day.xml,并返回对应的背景图片
    if player.day==0:xml_path,bg=(path/'data'/'language'/'frist.xml','frist_bg')
    
    elif player.day>=16 and len(thing)>=16:#存档处于核心抑制阶段
        number=0
        for past in ['comp','re','item','health']:
            if len(build[past])>=5:number+=1
        if number>=4:
            global movies_name
            xml_path,bg=(path/'data'/'language'/'finish.xml','frist_bg')#完成核心抑制
            movies_name=bgm('angle',movies_name)#特殊音乐

        else:xml_path,bg=(path/'data'/'language'/f'day16.xml','frist_bg')#没完成

    else:xml_path,bg=(path/'data'/'language'/f'day1.xml','frist_bg')#完成了新手教程
    return xml_path,bg

past_dicts={'0':'one','1':'two','2':'three','3':'max'}
past_dicts_bg = {'comp': 'comp_bg','re': 're_bg',
                 'item': 'item_bg','health': 'health_bg'}

def past(information):
    xml_path=path/'data'/'language'/str(information[0])/f'{past_dicts[information[1]]}.xml'
    bg=past_dicts_bg[information[0]]
    return xml_path,bg

# --- 声明背景音乐 ---#
movies_name=None
movies_name=bgm('04_OpTheme2',movies_name)#后续覆盖

if not player.information:#如果没有信息
    #--- 主线内容 ---#
    XML_TEXT,BG=main()#获取当前剧情的xml文件路径和背景图片名称
else:
    #--- 部门剧情 ---#
    XML_TEXT,BG=past(player.information)
    player.information=None#清空信息
    load_auido(player,build,thing)#载入信息&部署

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Font_Surface
from ..classes import Black_Ground as bg

tree=ET.parse(XML_TEXT)
root=tree.getroot()#解析xml文件&读取文件内容
sum_text=root.findall('dialog')#获取所有的文本行
sum_len=len(sum_text)#获取所有行的文本总长度

class system_data:#系统数据
    monse_key=None#当前鼠标指示
    text_list=-1#当前文本行数
    text_list2=text_list#当前文本行数(其二),用于判定是否有新文本行
    auto=False#是否自动推进文本
    wait=0#等待计数
    text_now=sum_text[text_list]#获取当前文本行的实例
    name_now=text_now.get('name')#获取当前文本行的名字
    content_now=text_now.get('content')#获取当前文本行的内容
    role_name=None#当前角色名称（代号）
    role_effect=None#当前角色差分（表情）

    def display():
        #如果当前文本行数(其二)不等于当前文本行数,则说明有新文本行
        if system_data.text_list2!=system_data.text_list:
            system_data.text_list2=system_data.text_list#同步文本行数
            text_now=sum_text[system_data.text_list]#获取当前文本行的实例
            system_data.name_now=text_now.get('name')#获取当前文本行的名字
            system_data.content_now=text_now.get('content')#获取当前文本行的内容
            system_data.role_name=text_now.get('NPC_type')#获取当前文本行的角色
            system_data.role_effect=text_now.get('expression')#获取当前文本行的角色表情

class skip:#跳过按钮
    def __init__(self,font=font_big):
        self.item=font.render('Skip',True,(255,255,255))
        self.rect=self.item.get_rect()
        self.rect.bottomright=(x-10,y-10)
        self.look=True

    def display(self,screen,mx,my):
        if self.look:
            screen.blit(self.item,self.rect)
            if self.rect.collidepoint(mx,my):
                return self.name
            
class auto:#自动推进按钮
    wait=30#等待计数
    def __init__(self,font=font_big):
        self.item=font.render('Auto',True,(255,255,255))
        self.rect=self.item.get_rect()
        self.rect.topright=(x-10,0+10)
        self.font=font
        self.color=(255,255,255)
        self.look=True

    def strees(self):
        system_data.auto=not system_data.auto
        if system_data.auto:self.color=(255,215,0)#如果修改后为自动推进，则改为金色，否则为白色
        else:self.color=(255,255,255)
        self.item=self.font.render('Auto',True,self.color)#重新渲染文本,以便修改颜色

    def display(self,screen,mx,my):
        if self.look:
            screen.blit(self.item,self.rect)
            if self.rect.collidepoint(mx,my):
                return self.name
            
from ..classes import Line_Surface
class speaking_frame:#对话框
    speed=2#文本推进速度
    def __init__(self):
        self.number=0#当前计数为零
        self.look=False#初始不可视化
        self.items={'frame':Line_Surface((x,y/5),(x/2,y*9/10),(0,0,0),alpha=200),
                    'name_frame':Line_Surface((0,0),(0,0),(0,0,0),alpha=200),
                    'name':Font_Surface('None',(0,0),font,(255,255,255),False),
                    'text':Font_Surface('None',(0,0),font_small,(255,255,255),False)}
        
    def set_content(self):#设置内容(只要设置内容，和坐标)
        #如果当前文本为None,则整体不可视化
        if system_data.content_now=='None':self.look=False
        else:#否则设置可视化,并更新文本内容
            self.look=True#设置可视化
            self.len=0#初始化文本长度

            self.text=system_data.content_now#设置文本
            #对text位置调整,使其在frame内有10像素的边距
            self.items['text'].rect.topleft=tuple(a+10 for a in self.items['frame'].rect.topleft)

            self.name=system_data.name_now#设置名称
            if self.name=='None':
                self.items['name'].look=False
                self.items['name_frame'].look=False#设置name_frame不可视化
            else:
                self.items['name'].set_content(self.name)#更新名称，同时判定是否可视化
                self.items['name'].rect.bottomleft=self.items['frame'].rect.topleft#对name位置调整
                size=self.items['name'].item.get_size()#获取名称的渲染实例的尺寸
                rect=self.items['name'].rect.center#获取名称的矩形区域的中央坐标
                self.items['name_frame']=Line_Surface(size,rect,(0,0,0),alpha=200)

    def display(self,screen):#显示对话框,自动推进文本
        if self.look:
            intput=None
            if self.len<len(system_data.content_now):#如果文本长度小于总长度
                if self.number<self.speed:self.number+=1
                else:#每次调用推进一次计数,当计数达到speed时才会推进文本
                    self.number=0#重置计数
                    self.len+=1#推进文本进度
                    self.items['text'].set_content(self.text[:self.len],center=False)#更新文本<--
            else:intput='complete'#当前播放完成逻辑

            for item in self.items.values():#显示所有元素
                output=item.display(screen)
                if output!=None:intput=output
            return intput
        return 'complete'#如果不可视化,则直接返回complete,以便跳过文本

from ..dicts import load_image
class role:
    effect=['common','smile','shy','dull','angry']
    def __init__(self):
        self.item=None#实体
        self.rect=pygame.Rect(x/2,y*2/3,0,0)#坐标
        self.name=None#名称
        self.dict=None#差分表
        self.effect=None#表情
        self.look=False#默认不可视化

    def set_self(self):
        if system_data.role_name=='None':#如果没有读取到有效名称，则不可视化
            self.look=False
        else:
            self.look=True#否则就可视化
            if system_data.role_name!=self.name:#更换差分表
                self.name=system_data.role_name#同步名称
                self.dict={i:load_image(f'{self.name}/{i}.png',height=500)
                            for i in role.effect}#形成差分表
            if system_data.role_effect!=self.effect:#更换差分
                self.effect=system_data.role_effect#同步状态
                self.item=self.dict[self.effect]#实现更换差分
                center=self.rect.center#备份中央坐标
                self.rect.size=self.item.get_size()#修正尺寸
                self.rect.center=center#复用中央坐标
        
    def display(self,screen):
        if self.look:screen.blit(self.item,self.rect)

class fundament:#元素(轨道)
    dicts={'bg':bg(x,y,BG),'role':role(),
           'speaking_frame':speaking_frame(),
           'skip':skip(),'auto':auto()}
    for name,item in dicts.items():item.name=name#重命名机制
   
    def display(screen,mx,my):
        intput=None#检测初始化
        for item in fundament.dicts.values():
            #同时判定可互动对象和不可互动对象
            try:output=item.display(screen,mx,my)
            except Exception:output=item.display(screen)
            if output!=None:intput=output#判断是否有反馈
        return intput

def ui(screen,screen_mode):
    mx,my = pygame.mouse.get_pos()#定位鼠标位置 用于碰撞判定()

    monse_key=None#初始化光标指示

    '''元素'''
    #在当前文本完成时会反馈complete,在全部文本完成时会直接跳转到工作界面
    monse_key=fundament.display(screen,mx,my)

    # --- 事件处理 ---#
    '''基础判定'''

    #如果当前文本播放完成或是第一行文本，则会在自动模式下自动推进到下一行文本
    if (monse_key=='complete'or system_data.text_list<0) and system_data.auto:#自动或手动翻页逻辑:
        if system_data.wait<auto.wait:system_data.wait+=1#如果等待计数小于设定值,则等待计数+1
        else:#否则推进文本
            system_data.wait=0
            system_data.text_list+=1#文本行数+1
            #如果文本行数大于总行文长度，跳转到工作界面
            if system_data.text_list>=len(sum_text):screen_mode='work'
            else:
                system_data.display()#更新系统数据
                fundament.dicts['role'].set_self()#设置角色内容
                fundament.dicts['speaking_frame'].set_content()#设置文本内容

    '''事件判定'''
    for event in pygame.event.get():#下列内容依赖于事件判定,只有在事件判定中才会被调用
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:#依赖于鼠标判定,只有在鼠标判定中才会被调用
            if monse_key=='skip'and event.button==1:screen_mode='work'#按下跳过键

            if monse_key=='auto'and event.button==1:#按下自动推进键
                fundament.dicts['auto'].strees()#修改自动推进状态

            #如果当前文本播放完成或是第一行文本，则会在点击鼠标后推进到下一行文本
            if (monse_key=='complete'or system_data.text_list<0) and event.button==1:
                system_data.text_list+=1#文本行数+1
                #如果文本行数大于总行文长度，跳转到工作界面
                if system_data.text_list>=len(sum_text):screen_mode='work'
                else:
                    system_data.display()#更新系统数据
                    fundament.dicts['role'].set_self()#设置角色内容
                    fundament.dicts['speaking_frame'].set_content()#设置文本内容

        elif event.type == pygame.KEYDOWN:pass#依赖于键盘判定,只有在键盘判定中才会被调用
    #print(monse_key)
    system_data.monse_key=monse_key#反馈当前鼠标指示

    return screen_mode
