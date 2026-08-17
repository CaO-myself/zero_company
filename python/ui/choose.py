import pygame
import sys
import random
import math
from ..dicts import save_auido
from ..dicts import save_setting
from ..dicts import load_auido
import xml.etree.ElementTree as ET
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 音效 ---#
from ..dicts import bgm
from ..dicts import auto_load_sounds
from ..dicts import play_se
SOUND=['choose','key']
SOUND_LINES=auto_load_sounds(SOUND)

# --- 字体 ---#
font_path=path/'fonts'
font = pygame.font.Font(font_path/'msyh.ttc', 36)
font_big = pygame.font.Font(font_path/'msyh.ttc', 44)
font_small = pygame.font.Font(font_path/'msyh.ttc', 28)

# --- 正式读取各类数据 ---#
player,build,thing=save_auido()
x,y=save_setting().now_mode[0]#屏幕大小读取逻辑

# --- 声明背景音乐 ---#
movies_name=None
movies_name=bgm('16_Story5',movies_name) # type: ignore

# --- ui加载 ---#
'''采用类&派生类的使用'''
from ..classes import Black_Screen
from ..classes import Key_Surface
from ..classes import Black_Ground as Bg

## ---# 定义类&常量 #--- ##
xml_path=path/'data'/'unvision'/'number.xml'
tree=ET.parse(xml_path)#解析xml文件
root=tree.getroot()#读取文件内容
unvision_list=root.findall('data')#以list形式存在，每一项都是实例

#异想体的字典采用xml导入
unvision_name={int(i.get('number')):i.get('name')for i in unvision_list}#序列：名字
unvision_cut={i.get('name'):i.get('content')for i in unvision_list}#名称：文字内容
unvision_song={i.get('name'):i.get('song')for i in unvision_list}#名字：歌名

def unvision_data(name):return{'name':name,'song':unvision_song[name],'effect':False,'pebox':0}
#名称   #是否安置？    #熟练度，最高100    #暂时想不到了...

class Cut:#提示框
    def __init__(self):
        self.look=True
        self.point=None#指向目标
        self.item=None#文字实例
        self.items=unvision_cut.values()#所有的语言提示
        self.key=None#背景框选
        self.alpha=200#E默认背景透明度
        self.goal=(x/2,y*4/5)#固定坐标

    def define(self, name=None):  # 修改方法签名，接收可选参数
        if name:
            # 如果直接传入了名称
            content = unvision_cut.get(name, "无描述")
        elif self.point and self.point in fundament.dicts:
            # 从point获取对象
            obj = fundament.dicts[self.point]
            if hasattr(obj, 'ub_name'):
                name = obj.ub_name
                content = unvision_cut.get(name, "无描述")
            else:
                return
        else:
            return
            
        self.item = font_big.render(content, True, (255, 255, 255))
        self.rect = self.item.get_rect()
        self.rect.center = self.goal#带入中央坐标
        self.key = pygame.Surface(self.rect.size)
        self.key.fill((0, 0, 0))
        self.key.set_alpha(self.alpha)  # 修复：这是方法调用，不是属性赋值
        
    def display(self, screen):
        if self.look and Sys_data.monse_key:
            if self.look and self.key and self.item:
                screen.blit(self.key, self.rect)
                screen.blit(self.item, self.rect)

class Unvision_box:#异想体盒子
    def __init__(self, ub_number, font, rect, look=False):
        self.item = pygame.Surface((100, 100))
        self.item.fill((0, 100, 100))
        self.rect = self.item.get_rect()
        self.rect.center = (x * 3 / 2, y / 2)#初始坐标
        self.goal = None
        self.lie = rect#目标坐标
        self.ub_name = unvision_name.get(ub_number, "未知")  # 修复：安全获取，ub_number已经是整数
        self.text = font.render(self.ub_name, True, (0, 0, 0))
        self.look = look
        self.effect = 'common'
        self.name = None  # 添加name属性初始化
        self.vx = 0  # 初始化速度属性
        self.vy = 0
        self.a = 0

    def go(self, mode=None, a=1):
        self.a = a
        if mode is None:#判定模式
            rect = self.lie
        else:
            rect = (self.lie[0], y*1.5)
        self.goal = rect
        lx, ly = (self.goal[0]-self.rect.centerx, self.goal[1]-self.rect.centery)#计算各个方向的距离
        total_distance = math.sqrt(lx**2+ly**2)#计算总距离
        
        if total_distance < 0.1:#原地移动安全保险
            self.rect.center = self.goal#到达目的
            return None
            
        total_v = math.sqrt(2*a*total_distance)#计算总速度
        dir_x, dir_y = (lx/total_distance, ly/total_distance)#计算速度比
        self.vx, self.vy = (total_v*dir_x, total_v*dir_y)#计算初速度
        self.effect = 'motion'#改为移动模式

    def display(self, screen, mx, my):
        if self.look == True:
            screen.blit(self.item, (round(self.rect.x), round(self.rect.y)))#浮点化平滑处理
            screen.blit(self.text, self.rect)#自主整数化处理
            if self.effect == 'motion':#执行速度效应
                self.rect.x, self.rect.y = self.vx+self.rect.x, self.vy+self.rect.y
                if self.vx > 0:
                    self.vx = max(0, self.vx - self.a)# 防止速度减过头变成负数
                elif self.vx < 0:
                    self.vx = min(0, self.vx + self.a)
                if self.vy > 0:
                    self.vy = max(0, self.vy - self.a)
                elif self.vy < 0:
                    self.vy = min(0, self.vy + self.a)
                if self.vx == 0 and self.vy == 0:
                    self.rect.center = self.goal#强制对齐
                    self.effect = 'common'
            if self.rect.collidepoint(mx, my):
                return self.name

class fundament:#元素(轨道)
    if player.day==0:#如果是第一天...
        selected_numbers=[1,1,1]
    else:
        # 获取所有可用的异想体编号
        available_numbers = list(unvision_name.keys())
    
        # 随机选择3个不同的编号
        if len(available_numbers) >= 3:
            selected_numbers = random.sample(available_numbers, 3)  # 不重复选择3个
        else:
            # 如果不够3个，则允许重复
            selected_numbers = random.choices(available_numbers, k=3)
    
    dicts = {
        'bg': Bg(x, y, 'choose_bg'),
        'box1': Unvision_box(selected_numbers[0], font, (x/4, y/2), False),
        'box2': Unvision_box(selected_numbers[1], font, (x/2, y/2), False),
        'box3': Unvision_box(selected_numbers[2], font, (x*3/4, y/2), False),
        'get': Key_Surface('提   取', (x/2, y*3/4), font),
        'cut': Cut(),
        'bs': Black_Screen(x, y, tick=255)}
    
    dicts['bs'].to_witer()#初始命令发布
    for name, item in dicts.items():
        item.name = name#重命名机制
    
    @staticmethod
    def display(screen, mx, my):
        output = None
        for index, item in fundament.dicts.items():
            input_val = None#检测初始化
            try:
                input_val = item.display(screen, mx, my)
            except TypeError:
                try:
                    input_val = item.display(screen)
                except Exception:
                    pass
            except Exception:
                pass
            if input_val is not None:
                output = input_val#判断是否有反馈
        return output
    
if player.day == 1:#盒子可视化
    fundament.dicts['box2'].look = True
else:
    fundament.dicts['box1'].look = True
    fundament.dicts['box2'].look = True
    fundament.dicts['box3'].look = True

# -- 前置准备 -- #
class Sys_data:
    monse_key = None
    type = 'common'
    point = None

def ui(screen, screen_mode):
    mx, my = pygame.mouse.get_pos()#定位鼠标位置 用于碰撞判定

    monse_key = None#初始化光标指示
    type_val = Sys_data.type#界面内状态继承

    '''元素'''
    monse_key = fundament.display(screen, mx, my)
    
    # --- 事件处理 ---#
    '''基础判定'''
    if Sys_data.monse_key != monse_key and monse_key is not None: #发声模块
        #前段判定光标状态改变，后段判断从无对象到有对象
        play_se('choose', SOUND_LINES)
        Sys_data.monse_key = monse_key#修改覆盖，避免反复判定

    if fundament.dicts['bs'].tick == 255 and type_val != 'common':#完成效果&跳出界面判定
        if Sys_data.point and hasattr(Sys_data.point, 'ub_name'):#安全验证
            thing.append(unvision_data(Sys_data.point.ub_name))#添加异想体的数据体，只会添加一个
            load_auido(player, build, thing)#保存数据
        screen_mode='building'#跳转界面

    # 修复Cut的更新逻辑
    if monse_key in ['box1', 'box2', 'box3']:
        box_obj = fundament.dicts.get(monse_key)
        if box_obj:
            # 更新cut的point并重新定义显示内容
            fundament.dicts['cut'].point = monse_key
            fundament.dicts['cut'].define(box_obj.ub_name)  # 传入名称

    '''事件判定'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:#按键&按下类事件判定
            if monse_key == 'get' and event.button == 1:  # 修复：使用==比较
                play_se('key', SOUND_LINES)
                fundament.dicts['get'].look = False#按钮消失
                for i in range(1, 4):#执行movtion模块
                    fundament.dicts[f'box{i}'].go()

            if monse_key in ['box1', 'box2', 'box3'] and event.button == 1:#box的点击选择逻辑
                obj = fundament.dicts.get(monse_key)#使用get防止对象不存在
                if obj:
                    obj.go(True)#执行下落行为
                    type_val = 'over'#命令模式改变
                    fundament.dicts['bs'].to_black()#黑屏效果
                    Sys_data.point = obj#反馈异想体自身,使point指向自己

    Sys_data.monse_key = monse_key#存入鼠标状态
    Sys_data.type = type_val#存入type状态

##############################################
    return screen_mode
