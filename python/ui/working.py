import pygame
import sys
import os
import ast
import random
import xml.etree.ElementTree as ET

from ..dicts import load_image
from ..dicts import save_auido
from ..dicts import load_auido
from ..dicts import save_setting

import xml.etree.ElementTree as ET
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 音效 ---#
from ..dicts import bgm
from ..dicts import boost_auidos
from ..dicts import auto_load_sounds
from ..dicts import play_se

SOUND=['choose','key','scream','cut']#启用音效
SOUND_LINES=auto_load_sounds(SOUND)

# --- 字体 ---#
font_path=path/'fonts'

font = pygame.font.Font(font_path/'msyh.ttc', 36)
font_big = pygame.font.Font(font_path/'msyh.ttc', 44)
font_small = pygame.font.Font(font_path/'msyh.ttc', 22)

# --- 读取各类数据 ---#
player,build,thing=save_auido()
x,y=save_setting().now_mode[0]



# --- 声明背景音乐 ---#
pygame.mixer.music.stop()

#---这个有用---#
pygame.init()# 禁用文本输入模式，这样会恢复到传统的KEYDOWN/KEYUP模式
pygame.key.set_text_input_rect(pygame.Rect(0,0,0,0))#设置一个不可见的输入框
pygame.key.stop_text_input()#停止文本输入

class system:
    monse_key=None
    tick=0#计时器
    tick_speed=1#时间流动
    cut_list=[]#提示列表
    type_val='working'#状态
    core=False#核心抑制标记
    movies_name=None#音乐状态
    barrage_number=0#字幕间隔计数
    
    song_list_number=0#总项列表index
    note_data_list=[]#总项列表(数据类)

    note_data_number=0#歌名列表index
    song_name_list=[]#歌名列表(歌曲原名),用于确认歌曲
    unvision_name_list=[]#异想体名称列表,用于确认名字

    unvision_rect=None#所选异想体的坐标
    unvision_number=None#异想体计数器，格式需要自己定义
    song_obj=None#异想体对象，格式需要自己定义

    total=0#总键数
    hit=0#打击数
    miss=0#失败数
    keep_hit=0#当前连续打击数
    max_hit=0#最大连续打击数
    successful=0#成功率

    def hit_over():
        system.hit+=1
        system.keep_hit+=1
        if system.keep_hit>system.max_hit:
            system.max_hit=system.keep_hit
        #print(system.keep_hit,system.max_hit,system.hit)

    def hit_miss():
        system.keep_hit=0
        system.miss+=1
        #print(system.keep_hit,system.max_hit,system.hit)

# --- ui加载 ---#
'''采用类&派生类的使用'''

from ..classes import Font_Angle_Surface

class effect_pool:
    def __init__(self):
        self.number=0#用于对象池的index
        self.items={}#这是对象池

        self.data=None#暂无数据

    def define(self,past):#启动核心抑制的部门,载入xml数据
        paths=path/'data'/'language'/past/'core.xml'
        tree=ET.parse(paths)
        root=tree.getroot()#解析xml文件&读取文件内容
        total_content=root.findall('dialog')#获取所有的文本行
        color=ast.literal_eval(root.get('color'))#获得颜色元组
        self.data=([i.get('content') for i in total_content],color)
        
    def addend(self):#与append错开,调用代表自动生成对象
        if self.data:
            content=random.choice(self.data[0])
            rect=(random.randint(0,x),random.randint(0,y))
            angle=random.randint(-30,30)
            color=self.data[1]
            item=barrage(content,rect,font,angle,color)
            self.items[self.number]=item#载入对象
            self.number+=1#推进
    
    def display(self,screen):#自动删除false对象
        if self.data:
            intput=[]
            for index,item in self.items.items():#字典必须要用解包方法
                output=item.display(screen)
                if output==False:intput.append(index)

            if intput:
                for index in intput:del self.items[index]

system.effect_pool=effect_pool()

class barrage:
    def __init__(self,content,rect,font,angle,color):
        self.look=True#可视化
        self.content=content#载入总文本
        self.core=rect#核心坐标
        self.alpha=255#显示
        self.number=[0,0]#计数
        self.item=Font_Angle_Surface(content[:1],rect,font,angle,color)
    
    def display(self,screen):
        if self.look:
            if self.number[0]>10:#0.1秒展开一个字
                new=self.content[:self.number[1]+1]#获得部分文本
                if new==self.content:#文本完全展开
                    self.alpha-=2
                    self.item.set_alpha(self.alpha)
                else:
                    self.number[0]=0
                    self.number[1]+=1
                    self.item.set_content(self.content[:self.number[1]+1])
            else:self.number[0]+=1

            self.item.display(screen)#显示

            if self.alpha<=0:return False#如果消失就删除

key_list = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f,
            pygame.K_j, pygame.K_k, pygame.K_l, pygame.K_SEMICOLON]
lane_type={i:key_list[i] for i in range(0,8)}
key_image={name:load_image(f'{name}_key.png')for name in['rad','wither','black','organ','common']}

line_rect={i:(x/2-525+i*150,-100) for i in range(8)}#需要先定义line_rect,因为note_track依赖它

from ..classes import Line_Surface
from ..classes import Image_Surface
from ..classes import Font_Surface

class note_track:
    line_rect={i:(x/2-525+i*150,-100) for i in range(8)}
    key_list=['a','s','d','f','j','k','l',';']

    def __init__(self):
        self.look=True if system.comp_level>=0 else False
        look=True if system.comp_level>=1 else False
        self.items={'line':Line_Surface((x,5),(x/2,y*8/9)),
                    **{str(i):Image_Surface('strass',(line_rect[i][0],y*8/9)) for i in range(8)},
                    **{str(i+8):Font_Surface(note_track.key_list[i],(line_rect[i][0],y*8/9-60),
                                           font_small,look=look) for i in range(8)}}
    def display(self,screen):
        if self.look:
            for item in self.items.values():item.display(screen)

class note:#下落的键位
    speed=5
    def __init__(self, tick, lane, note_type, duration):
        self.item=key_image[note_type]#音符外貌类型
        self.type=note_type#音符类型
        self.tick=int(tick)#音符出现的时刻
        self.rect=self.item.get_rect()#生成至指定的轨道
        self.lane=lane_type[int(lane)]#记录所在音轨
        self.goal_rect=note_track().items[lane].rect#依赖fundament构建rect目标
        self.rect.center=line_rect[int(lane)]#同上内容
        self.duration=int(duration)# 音符的需要点击的次数
        self.effect=True#状态
        self.number = 0  # 添加number属性

    def display(self,screen):
        self.rect.centery+=note.speed*system.tick_speed#在时间流速许可的前提下，进行下落
        
        if self.effect==True:#在完成碰撞之后，无论什么时候都可以完成按下判定
            if self.rect.colliderect(self.goal_rect):#如果反馈有效
                self.effect=self.lane#则设置好effect,为int格式
        screen.blit(self.item,self.rect)

        if self.rect.y>=y:return False#过线自我销毁逻辑
        else:return self.effect#代表可以按下

# --- 写入独立音乐加载函数 ---#
def load_sound(path):#加载曲目
    tree=ET.parse(path)
    root=tree.getroot()

    bpm=root.get('bpm')#用于显示歌名
    song=root.get('song')#获取对应的歌名
    song_name=root.get('song_name')#获取乐曲的基本信息
    system.song_name_list.append(song)#添加到歌名列表
    system.unvision_name_list.append(song_name)#添加到异想体名称列表
    system.cut_list.append(f"乐谱:{song_name} —— 编号:{bpm}")#直接载入曲目的编号&名称

    chart_data=[]#chart是列表形式，每一项都是一个note实例
    for note_elem in root.findall('note'):
        tick=note_elem.get('tick')#获取属性
        lane=note_elem.get('lane')#lane是‘0’，‘1’，‘2’...
        note_type=note_elem.get('type')
        duration=note_elem.get('duration',1)#duration 如果没有则默认为 1
        note_obj=note(tick, lane, note_type, duration)# 实例化
        chart_data.append(note_obj)#加入列表

    system.total+=len(chart_data)#记录总音符数
    return chart_data#chart是列表形式，每一项都是一个note实例

# --- 读取曲目配置&数据 ---#
if not player.information[0]:#格式是([song1,song2,...],[(past,obj),(past,obj),...])

    #--- 部门等级常量 ---#
    system.comp_level = len(build['comp']) 
    system.re_level = len(build['re']) 
    system.item_level = len(build['item']) 
    system.health_level = len(build['health']) 

    '''# ---在这里调整乐曲--- #'''
    song_path=path/'data'/'song'/'Neutral.xml'
    system.note_data_list.append(load_sound(song_path))#加载&载入数据
else:#如果有选中
    if len(player.information)>=3:#有核心抑制

        system.core=player.information[2]#调出core标记
        system.effect_pool.define(system.core)#载入xml字幕数据(依赖core)

        player.information=(player.information[0],player.information[1])#清除core标记，避免影响读取
    
    #--- 部门等级常量 ---#
    system.comp_level = len(build['comp']) if system.core != 'comp' else -1
    system.re_level = len(build['re']) if system.core != 're' else -1
    system.item_level = len(build['item']) if system.core != 'item' else -1
    system.health_level = len(build['health']) if system.core != 'health' else -1

    for name in player.information[0]:
        song_path=path/'data'/'song'/f'{name}.xml'#得到路径
        system.note_data_list.append(load_sound(song_path))#加载&载入数据

system.unvision_rect=player.information[1]#调用异想体坐标
player.information=None#消除信息
load_auido(player,build,thing)#保存

health_file=True if os.path.exists(path/'data'/'health.dat') else False#无敌(haelth)模式
black_file=True if os.path.exists(path/'data'/'black.dat') else False#无敌(black)模式

class health_system:
    damage=30
    def __init__(self):
        self.look=True if system.comp_level>=3 else False#这里的可视化只决定能否实时看见自己的生命值而已
        self.life=True
        self.max_health=100
        self.health=100
        self.wither=50
        self.number=0
        self.core=(x,y/2)
        self.items={'botton':Line_Surface((10,y),self.core,(255,0,0)),
                    'health':Line_Surface((10,y),self.core,(0,255,0)),
                    'wither':Line_Surface((10,0),self.core),
                    'wither_screen':Line_Surface((x,y),(x/2,y/2),alpha=0)}

    def rad_hurt(self,damage=damage):#红色伤害
        self.health=max(0,self.health-damage)

    def wither_hurt(self,damage=damage):#白色伤害
        self.wither=max(0,self.wither-damage)
    
    def black_hurt(self,damage=damage):#黑色伤害
        self.health=max(0,int(self.health-(damage/2)))
        self.wither=max(0,int(self.wither-(damage/2)))
    
    def organ_hurt(self,damage=damage):#蓝色伤害
        self.max_health=max(1,self.max_health-damage)
        self.health=min(self.health,self.max_health)

    def common_hurt(self,damage=damage):#普通伤害
        if damage:pass

    def health_recover(self,amount=None):#生命恢复&(核心抑制流血)
        if amount:self.health=min(self.max_health,self.health+amount)#指定恢复
        else:self.health=min(self.max_health,self.health+system.health_level)

    def wither_recover(self,amount=None):#理智恢复
        if amount:self.wither=min(50,self.wither+amount)
        else:self.wither=min(50,self.wither+system.health_level/2)

    def set_size(self):
        self.items['health'].set_size((10,y*self.health/100))
        self.items['health'].rect.bottom=y

        self.items['wither'].set_size((10,y*(1-self.max_health/100)))#先乘除后加减
        self.items['wither'].rect.top=0
        if black_file:now_alpha=0
        else:now_alpha=255-self.wither*2.55*2
        if now_alpha!=self.items['wither_screen'].alpha:
            self.items['wither_screen'].set_alpha(now_alpha)#将0-100的数值映射到0-255的alpha通道

    def display(self,screen):
        if self.health<=0:#死亡
            if not health_file:#如果没有开启无敌模式
                self.life=False
                self.health=0
                self.wither=100#恢复理智

        else:#存活
            if self.number<30:self.number+=system.tick_speed#0.5秒恢复一次(一倍时间流速下)
            else:
                self.number=0
                self.wither_recover()#恢复理智值
                health=fundament.dicts['health_system'].health
                if system.core=='health'and health>2:self.rad_hurt(2)#消耗生命值(不会致死)
                else:self.health_recover()#恢复生命值
            
            self.set_size()#调整尺寸&坐标&透明度
            if self.look:    
                intput=None
                for item in self.items.values():
                    output=item.display(screen)
                    if output!=None:intput=output#判断是否有反馈
                return intput
            else:self.items['wither_screen'].display(screen)

class progress_bar:
    def __init__(self):
        self.look=True if system.comp_level>=2 else False
        self.total=None
        self.miss=0
        self.hit=0
        
        self.items={'hit':Line_Surface((0,10),(0,0),(0,255,0)),
                    'miss':Line_Surface((0,10),(x,0),(255,0,0))}
        
    def display(self,screen):
        if self.look:
            if self.total!=system.total:self.total=system.total
            if self.hit!=system.hit:
                self.hit=system.hit
                self.items['hit'].set_size((x*self.hit/self.total,10),False)
            if self.miss!=system.miss:
                self.miss=system.miss
                self.items['miss'].set_size((x*self.miss/self.total,10),False)
                self.items['miss'].rect.right=x

            for item in self.items.values():item.display(screen)

# --- 新增：成绩结算面板类 ---#
from ..classes import Frame_Surface
from ..classes import Key_Surface

class Result_panel:
    Surface_line=['frame','text','content','over','key']
    Surface_rect={'frame':[0,0],'text':[0,-150],'content':[0,-100],
                  'over':[0,0],'together':[0,-50],'key':[0,500]}
    
    def __init__(self):
        self.rect=pygame.Rect(x/2,0,0,0)
        self.goal=(x/2,y/2)
        self.look=False
        self.down=False
        self.speed_v=5
        self.items={'frame':Frame_Surface((400,400),self.rect.center,3,frame_color=(0,100,100)),
                    'text':Font_Surface('同步完成',self.rect.center,font_big),
                    'content':Font_Surface('请输入文本',self.rect.center,font_small),
                    'over':Font_Surface('成功率:0%',self.rect.center,font,(255,215,0)),
                    'key':Key_Surface('结束同步',self.rect.center,font,name='key')}

    def set(self):#结算数据
        if not fundament.dicts['health_system'].life:#添加‘同步失败’
            self.items['text'].set_content('同步失败')
            self.items['text'].set_color((255,0,0))
        if system.item_level>0:
                        compory=int(system.successful/(6-system.item_level))#取得提升的pebox
                        for past,obj in system.unvision_rect:#历遍每个坐标，并增加pebox
                            now_pebox=build[past][int(obj)]['pebox']
                            build[past][int(obj)]['pebox']=min(100,now_pebox+compory)
        system.successful=int(100*system.hit/system.total)
        self.items['content'].set_content(f'共有{system.total}个节点,同步成功了{system.hit}个')
        self.items['over'].set_content(f'成功率:{system.successful}%')
        self.look=True

    def set_rect(self):
        centerx,centery=self.rect.center
        for key in Result_panel.Surface_line:#坐标矫正
            cx=centerx+Result_panel.Surface_rect[key][0]
            cy=centery+Result_panel.Surface_rect[key][1]
            self.items[key].rect.center=(cx,cy)#用于其他的对象
            self.items[key].center=(cx,cy)#用于文字对象

    def display(self,screen,mx,my):
        if self.look:
            intput=None
            self.set_rect()#坐标矫正

            for item in self.items.values():#渲染
                try:output=item.display(screen,mx,my)
                except Exception:output=item.display(screen)
                if output!=None:intput=output#反馈

            if not self.down:#下落判定
                self.rect.y = max((self.goal[1] - self.rect.y) / self.speed_v, 1) + self.rect.y
                if self.rect.y >= self.goal[1]:
                    self.rect.y = self.goal[1]
                    self.down = True
            return intput#反馈

class hit:
    def __init__(self):
        self.core=(x/2,y/9)
        self.max_hit=system.max_hit
        self.keep_hit=system.keep_hit
        self.look=True if system.comp_level>=2 else False
        self.items={'keep':Font_Surface(str(self.keep_hit),self.core,font_big),
                    'max':Font_Surface(str(self.max_hit),(self.core[0],self.core[1]+30),font_small)}
        self.items['max'].set_alpha(100)#max特殊透明度处理

    def display(self,screen):
        if self.look:
            if system.max_hit!=self.max_hit:
                self.max_hit=system.max_hit
                self.items['max'].set_content(str(self.max_hit))

            if system.keep_hit!=self.keep_hit:
                self.keep_hit=system.keep_hit
                self.items['keep'].set_content(str(self.keep_hit))

                if self.keep_hit>=self.max_hit:self.items['keep'].set_color((255,215,0))
                else:self.items['keep'].set_color((255,255,255))
        
            for item in self.items.values():item.display(screen)#调用的时候不需要加上self

class surface_Pool:
    list = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f,
            pygame.K_j, pygame.K_k, pygame.K_l, pygame.K_SEMICOLON]
    #dicts={'rad':system}...#在fundament中定义好了

    def __init__(self):
        self.now_id = {key: 0 for key in surface_Pool.list}
        self.items = {key: {} for key in surface_Pool.list}

    def addend(self, item, track_key=None):
        """添加对象到指定轨道"""
        # 如果item有lane属性，自动分配轨道
        if track_key is None and hasattr(item, 'lane'):track_key = item.lane
        
        if track_key not in self.items:return#错误：无效的轨道键
            
        item_id = self.now_id[track_key]
        item.number = item_id
        self.items[track_key][item_id] = item
        self.now_id[track_key] += 1

    def get_status(self):
        """获取对象池状态"""
        total = 0
        note_count = 0
        cut_count = 0
        for track_dict in self.items.values():
            total += len(track_dict)
            for item in track_dict.values():
                if isinstance(item, note):
                    note_count += 1
                elif isinstance(item, cut):
                    cut_count += 1
        return total, note_count, cut_count

    def hand_del(self, event_key):#手动删除
        """根据按键删除对应轨道中的匹配对象"""
        if event_key in self.items and self.items[event_key]:
            for item_id, item in list(self.items[event_key].items()):
                if hasattr(item, 'effect') and item.effect == event_key:
                    del self.items[event_key][item_id] # 只删除第一个匹配的
                    system.hit_over()#命中
                    if system.core=='health':#自身部核心抑制
                        health=fundament.dicts['health_system']
                        health.health_recover(3)#3点生命
                        health.wither_recover(1)#1点理智
                    break#<--作用是中断历遍

    def display(self, screen):#自动删除
        """显示所有对象，并清理标记为删除的对象"""
        to_delete = []
        for track_key, track_dict in self.items.items():#搜索所有需要删除的对象（坐标）
            for item_id, item in list(track_dict.items()):
                output = item.display(screen)
                if output == False:
                    to_delete.append((track_key, item_id))
        
        for track_key, item_id in to_delete:#依照坐标删除对象
            if track_key in self.items and item_id in self.items[track_key]:
                type=self.items[track_key][item_id].type#锁定按键类型
                system.hit_miss()#未命中

                if system.song_obj=='helper':
                    system.unvision_number+=1#计数器增加
                    surface_Pool.hurt_type[type](30+10*system.unvision_number)#造成伤害影响
                    fundament.dicts['cut'].set_content('异想体造成的伤害提高了',(255,0,0))

                elif system.song_obj=='echo':
                    system.unvision_number[0]=10#流血10次
                    surface_Pool.hurt_type[type]()#造成伤害影响
                    fundament.dicts['cut'].set_content('生命开始流逝',(255,0,0))
                
                else:surface_Pool.hurt_type[type]()#造成伤害影响
                del self.items[track_key][item_id]#删除对象

system.surface_pool=surface_Pool()#启用对象池

class cut():#提示通报
    speed=2
    def __init__(self):
        self.look=False#不可视化
        self.font=font_big#载入字体
        self.item=None#默认自身不存在
        self.core=(x/2,y/5)#设定中心坐标
        self.number=0#透明计数
        self.alpha=0#设置透明度
        self.alpha_number=False#设置透明计数

    def set_content(self,content,color=(255,255,255)):
        self.number=0#重置计数
        self.alpha_number=False#重置透明计数
        self.item=self.font.render(content,True,color)#构建主体
        self.rect=self.item.get_rect(center=self.core)#设定坐标
        self.look=True#可视化

    def display(self,screen):
        if self.look:
            self.copy=self.item.copy()#复制item对象
            self.copy.set_alpha(self.alpha)#修改alpha通道
            screen.blit(self.copy,self.rect)#映射最终对象
            self.number+=cut.speed*system.tick_speed#推进计数
            self.alpha=int(17 * (self.number-30) * (240 - (self.number-30)) / 720)#改变透明度
            if self.alpha>0:self.alpha_number=True#调整计数
            if self.alpha_number and self.alpha <= 0:self.look=False#使命完成！

class fundament:#元素
    dicts={'note_track':note_track(),'progress_bar':progress_bar(),
           'health_system':health_system(),'hit':hit(),'cut':cut(),
           'result_panel':Result_panel()}
    for name,item in dicts.items():item.name=name#重命名机制

    @staticmethod
    def display(screen,mx,my):
        output=None
        for item in fundament.dicts.values():#获得对象
            try:intput=item.display(screen,mx,my)
            except Exception:intput=item.display(screen)
            if intput!=None:output=intput#判断是否有反馈
        return output
    
surface_Pool.hurt_type={'rad':fundament.dicts['health_system'].rad_hurt,
                        'wither':fundament.dicts['health_system'].wither_hurt,
                        'black':fundament.dicts['health_system'].black_hurt,
                        'organ':fundament.dicts['health_system'].organ_hurt,
                        'common':fundament.dicts['health_system'].common_hurt,}

fundament.dicts['cut'].set_content(system.cut_list[0])#显示cut

if system.core:
    play_se('cut',SOUND_LINES)#核心抑制开始
    system.movies_name=bgm('10_Emergency2',system.movies_name)#播放二级警报
else:system.movies_name=bgm(system.song_name_list[0],system.movies_name)#播放初始（第一首）音乐

def ui(screen,screen_mode):
    mx,my = pygame.mouse.get_pos()#定位鼠标位置 用于碰撞判定
    monse_key=None#初始化光标指示

    '''元素'''
    monse_key=fundament.display(screen,mx,my)
    '''效果池'''
    system.effect_pool.display(screen)
    '''对象池'''
    system.surface_pool.display(screen)

    # --- 事件处理 ---#
    '''基础判定'''
    if system.monse_key != monse_key and monse_key is not None:#当鼠标指向改变而且不是空白
        play_se('choose', SOUND_LINES)#发声
        system.monse_key = monse_key#同步
    
    if system.core:
        system.barrage_number+=1#推进字幕计数
        if system.barrage_number>=random.randint(60,90):#1到1.5秒间隔
            if system.type_val=='working':system.effect_pool.addend()#增加字幕
            system.barrage_number=0

    # 生成音符 #
    life=fundament.dicts['health_system'].life
    if system.note_data_number < len(system.note_data_list) and life:#播放列表没有播放完成且存活
        current_chart = system.note_data_list[system.note_data_number]#取出播放列表具体项
        if system.song_list_number < len(current_chart):#播放项没有完成
            obj = current_chart[system.song_list_number]#获得具体实例
            
            if not obj.tick>system.tick:#如果到时间推进
                system.surface_pool.addend(obj)#生成实例
                system.song_list_number+=1#推进计数
            else:pass#否则就继续等

        else:#当前播放项完成了
            total_notes = system.surface_pool.get_status()[0]#获得剩余对象
            if total_notes == 0 and system.type_val == 'working':#屏幕上没有对象了
                system.song_list_number=0#重置单首曲子的播放进度
                system.note_data_number+=1#推进播放列表
                #永久保留时间流速(沉默的代价)

                if system.note_data_number < len(system.cut_list):#如果还有下一首
                    system.tick=0#重置计数
                    system.unvision_number=None#重置异想体计数器
                    #显示cut&改播音乐
                    fundament.dicts['cut'].set_content(system.cut_list[system.note_data_number])
                    if system.core:
                        system.movies_name=bgm('10_Emergency2',system.movies_name)
                    else:system.movies_name=bgm(system.song_name_list[system.note_data_number],
                                       system.movies_name)
            else:pass#等到没有对象存在

    else:# 检查游戏是否结束
        total_notes = system.surface_pool.get_status()[0]
        if (total_notes == 0 and system.type_val == 'working')or not life:#屏幕上没有对象了或者死亡了
            system.type_val = 'over'
            fundament.dicts['result_panel'].set()
            if system.core:play_se('cut',SOUND_LINES)#核心抑制结束
            else:pygame.mixer.music.stop()#只有在非核心抑制的时候才会停
           
    '''异想体机制判定(常规)'''
    if not system.note_data_number<len(system.unvision_name_list):
        system.song_obj=system.unvision_name_list[-1]#取最后一项
    else:system.song_obj=system.unvision_name_list[system.note_data_number]#当前异想体的名称

    if system.song_obj in ['clock','echo','pride','helper','hug']:#有机制的异想体判定
        if system.song_obj=='pride' and system.unvision_number==None:#傲慢
            item=fundament.dicts['health_system']#取出对象(可变对象，指向一致)
            item.organ_hurt(50)#造成50点蓝色伤害
            system.unvision_number=True#完成伤害判定
            if item.max_health==1:item.life=False#直接击杀,不受'无敌保护'影响
                
        if system.song_obj=='helper' and system.unvision_number==None:#小帮手
            system.unvision_number=0#完成格式转换
        if system.song_obj=='hug' and system.unvision_number==None and system.tick>=3420:#爱玛丽
            system.unvision_number=True#完成判定
            play_se('scream',SOUND_LINES)#吼叫

        if system.song_obj=='echo':#歌唱机
            if system.unvision_number==None:system.unvision_number=[0,0]#完成格式转换,[流血次数,流血间隔]
            else:
                if system.unvision_number[0]>0:#存在流血,开始计数
                    if system.unvision_number[1]>30:
                        system.unvision_number[1]=0#每0.5秒触发判定
                        fundament.dicts['health_system'].rad_hurt(3)#造成3点红色伤害(共计30点)
                        fundament.dicts['health_system'].number=-30#抑制治疗效果(延长至一秒)
                        system.unvision_number[0]-=1#层数减一
                    else:system.unvision_number[1]+=1

        if system.song_obj=='clock':#沉默的代价
            if system.unvision_number==None:system.unvision_number=[0,[1020,2805,7320,8405]]#完成格式转换
            else:
                data=system.unvision_number#取出数据(list可变对象,指向一致)
                if data[0]<len(data[1]) and system.tick>=data[1][data[0]]:
                    data[0]+=1#有if条件作为判定,可以直接递增
                    system.tick_speed+=0.2#时间加速
                    fundament.dicts['cut'].set_content('时间流速加快了',(135, 206, 235))

    '''事件判定'''
    events = pygame.event.get()
    for event in events:
        if event.type==pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type==pygame.MOUSEBUTTONDOWN:
            if monse_key=='key'and event.button==1:
                play_se('key',SOUND_LINES)
                #同步成功后，结算保存&天数加一,天数限制在16
                if fundament.dicts['health_system'].life:
                    player.day=min(16,player.day+1)
                    if system.re_level>0:#循环部门增益
                        energy=int(system.hit+system.max_hit/(6-system.re_level))
                        player.energy+=energy#连击得分

                    if system.item_level>0:#整体部门增益
                        compory=int(system.successful/(6-system.item_level))#取得提升的pebox
                        for past,obj in system.unvision_rect:#历遍每个坐标，并增加pebox
                            now_pebox=build[past][int(obj)]['pebox']
                            build[past][int(obj)]['pebox']=min(100,now_pebox+compory)

                    if system.core:#核心抑制增益
                        build[system.core].append('core')#载入核心抑制标记

                    load_auido(player,build,thing)#保存到即时数据
                    boost_auidos()#保存备份数据
                screen_mode='loading'

        elif event.type==pygame.KEYDOWN:
            if event.key in surface_Pool.list:
                system.surface_pool.hand_del(event.key)
            
            if event.key == pygame.K_SPACE:#空格暂停
                if system.song_obj=='clock':#减速暂停
                    item=fundament.dicts['cut']#取出对象

                    if system.tick_speed>1:
                        system.tick_speed-=0.2#时间流速下降
                        fundament.dicts['health_system'].organ_hurt(33)#造成33点蓝色伤害
                        item.set_content('我们已经付出了代价',(135,206,235))
                else:system.tick_speed = 0 if system.tick_speed > 0 else 1#正常暂停
                
                if not system.core:#音乐暂停
                    if system.tick_speed==0:pygame.mixer.music.pause()
                    else:pygame.mixer.music.unpause()

        elif event.type==pygame.KEYUP: pass

    system.tick+=system.tick_speed#推进计时

    system.monse_key = monse_key#存入鼠标状态(独一)

    return screen_mode
