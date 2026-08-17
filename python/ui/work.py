import pygame
import sys
import math
from ..dicts import load_image
from ..dicts import save_auido
from ..dicts import load_auido
from ..dicts import save_setting
from ..dicts import boost_auidos
from pathlib import Path
path=Path(__file__).resolve().parent.parent.parent#获取当前脚本所在的文件夹的绝对路径

# --- 音效 ---#
from ..dicts import auto_load_sounds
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
from ..dicts import bgm

# --- ui加载 ---#
'''采用类&派生类的使用'''

from ..classes import Font_Surface
from ..classes import Image_Surface
from ..classes import Line_Surface

class total_note:
    def __init__(self):
        list_rect=[(x/6,y*15/36),(x/2,y*15/36),(x/6,y*29/36),(x/2,y*29/36)]
        self.items={str(i):note(str(i),list_rect[i])for i in range(0,4)}#字符名称为'0','1','2','3'
        self.point=None
        self.look=True

    def display(self,screen,mx,my):
        if self.look:
            intput=None
            for item in self.items.values():
                if self.point!=system.point:#如果指向改变了
                    item.define()#对某一对应单元格更新
                output=item.display(screen,mx,my)
                if not output==None:intput=output
            self.point=system.point#同步
            return intput
    
class note:
    size=font_big.render('安置异想体',True,(0,0,0)).get_size()
    def __init__(self,name,rect):
        self.name=name#载入名称
        self.core=rect#载入坐标
        self.look=False#不可视化
        self.point=None#没有指向
        self.data=None#默认为空白
        self.color=(255,255,255)#选中高亮
        self.items={'information':None,
                    'key':Key_Surface('安置异想体',rect,font_big,(255,215,0),name=self.name),
                    'cut':Font_Surface('部门建设等级过低',rect,font_small,(255,255,255)),
                    'resonance':Key_Surface('  共振  ',(self.core[0],self.core[1]+80),
                                            font_small,name=str(int(self.name)+4))}

    def define(self):
        if system.point==None:
            self.point=None#取消指向
            self.look=False#没有指向则改为不可视化
        else:
            self.look=True#否则就可视化
            if int(self.name)<len(build[system.point]):#如果列表项有异想体，就读取数据
                #修改&添加名称&熟练度(pebox)&双重引号记得区分！！！
                self.data=build[system.point][int(self.name)]#载入数据(数据类型为字典)

                if self.data.get('color'):self.color=(255,215,0)#如果有数据，那就高亮
                else:self.color=(255,255,255)#否则正常显示

                item=Font_Surface(f'{self.data["name"]}-{self.data["pebox"]}%',
                                  self.core,font,self.color)
                self.items['information']=item#载入信息

                if self.data['effect']:#如果已经安置好了
                    self.point='information'
                else:self.point='key'#否则就指向'安置异想体'

            else:#否则肯定是没有这个单元格
                self.point='cut'#指向等级过低
                self.data=False#否定数据
                self.items['information']=None#清空信息
        
    def display(self,screen,mx,my):
        if self.look:
            if self.point=='cut': return self.items[self.point].display(screen)
            if self.point=='key':return self.items[self.point].display(screen,mx,my)#可互动
            if self.point=='information':
                self.items[self.point].display(screen)#本体不可互动(font)
                output=None
                if player.energy and self.data['pebox']<100:#有能量而且没有完成同步
                    output=self.items['resonance'].display(screen,mx,my)
                if self.items[self.point].rect.collidepoint(mx, my):
                    output=self.name#额外判定互动
                return output
            
from ..classes import Font_Surface

class core_key:
    def __init__(self):
        self.bit=None
        self.point=None
        self.look=True
        self.items={'font':Font_Surface('所有异想体完成同步后可开启核心抑制',(x/3,y/6),font_small),
                    'key_off':Key_Surface('  核心抑制  ',(x/3,y/6),font,name='key_off'),
                    'key_on':Key_Surface('  核心抑制  ',(x/3,y/6),font,key_color=(255,0,0),
                                         name='key_on')}
        self.items['font'].rect.bottom=y*2/9#坐标调整
        for item in ['key_on','key_off']:
            obj=self.items[item]
            obj.rect.bottomright=(x*2/3,y*2/9)
            obj.goal=obj.rect.center

    def define(self):#调整指向
        if system.point and len(build[system.point])==4:#恰好等于四(防止核心之后的时候)
            number=0
            for i in range(4):
                pebox=build[system.point][i].get('pebox')
                if pebox and pebox>=100:number+=1
            self.point='key_off'if number>=4 else'font'
        else:self.point=None
        
    def display(self,screen,mx,my):
        if self.look:
            if self.bit!=system.point:
                self.bit=system.point#同步
                self.define()#更新

            if self.point:#有指向就显示对应的对象
                try:return self.items[self.point].display(screen,mx,my)
                except Exception:self.items[self.point].display(screen)
            else:pass#没有指向就什么也没有
        
class total_line:
    items=['top','right','bottom','left','line1','line2','line3','line4','text']

    def __init__(self,look=True):
        self.look=look
        self.items={'top':Line_Surface((x,8),(x/2,0)),
                    'right':Line_Surface((8,y),(x,y/2)),
                    'bottom':Line_Surface((x,8),(x/2,y)),
                    'left':Line_Surface((8,y),(0,y/2)),
                    'line1':Line_Surface((5,y),(x*2/3,y/2)),
                    'line2':Line_Surface((x*2/3,5),(x/3,y*2/9)),
                    'line3':Line_Surface((x*2/3,3),(x/3,y*11/18)),
                    'line4':Line_Surface((3,y*7/9),(x/3,y*11/18)),
                    'text':Font_Surface('工作安排',(x/3,y/9),font_big),
                    'smoud_round':Image_Surface('smoud_round',(x*5/6,y/2),True)}

    def define(self):#检测自身是否变为红色
        color=(255,255,255) if system.type_val=='common'else (255,0,0)
        for item in total_line.items:self.items[item].set_color(color)
    
    def display(self,screen):
        if self.look:
            result=None
            for item in self.items.values():
                output=item.display(screen)
                if output!=None:result=output#判断是否有反馈
            return result
        
class total_past:
    def __init__(self,look=True):
        self.look=look
        self.items={'comp':past_image('comp_logo',(x*5/6,y/2-100),False),
                    're':past_image('re_logo',(x*5/6,y/2+100),False),
                    'item':past_image('item_logo',(x*5/6+100,y/2),False),
                    'health':past_image('health_logo',(x*5/6-100,y/2),False),}
        for name,item in self.items.items():item.name=name#重命名机制
    def display(self,screen,mx,my):
        if self.look:
            result=None
            for item in self.items.values():
                output=item.display(screen,mx,my)
                if output!=None:result=output#判断是否有反馈
            return result
        
class past_image():
    def __init__(self,image,rect,look=False):
        self.item=load_image(f"{image}.png",50,50)
        self.unitem=load_image(f"un{image}.png",50,50)
        self.rect=self.item.get_rect()
        self.rect.center=rect
        self.look=look

    def display(self,screen,mx,my):
        if self.look:#当point指向自己或者受到碰撞时，高亮显示
            screen.blit(self.unitem,self.rect)
            if (system.point == self.name) or self.rect.collidepoint(mx, my):
                screen.blit(self.item, self.rect)
            if self.rect.collidepoint(mx, my):return self.name

re_level=len(build['re'])
class energy:
    def __init__(self):
        self.look=True
        self.energy=player.energy
        self.item=Font_Surface(f'持有{self.energy}点energy',(0,0),font_small)
        self.item.rect.topleft=(10,10)

    def display(self,screen):
        if self.look:
            if self.energy!=player.energy:
                self.energy=player.energy
                self.item.set_content(f'持有{self.energy}点energy',center=False)#不保留中央坐标
            if re_level>0:self.item.display(screen)

class rad_screen:
    def __init__(self):
        self.number=0
        self.look=False
        self.item=Line_Surface((x,y),(x/2,y/2),(255,0,0))
        self.alpha=0

    def display(self,screen):
        self.look=True if system.type_val=='core' else False#实时判定自身是否出现
        if self.look:
            self.number+=1
            self.alpha=(math.sin(self.number*math.pi/60)+0.75)*20#闪烁
            self.item.set_alpha(self.alpha)
            self.item.display(screen)

from ..classes import Black_Screen as bs
from ..classes import Image_Surface
from ..classes import Key_Surface

past_item=['comp','re','item','health']#可赋予高光反应的目标列表
must_number=min(int(len(thing)/2),4)

# --- 声明函数 --- #
def del_color(all_data):
    for dept in all_data.values():
        for cell in dept:
            if cell!='core':cell.pop('color', None)
    return all_data

class fundament:#元素(轨道)
    dicts={ 'core_key':core_key(),
            'total':total_line(),
            'pasts':total_past(),
            'note':total_note(),
            'energy':energy(),
            'go':Key_Surface('    开始同步    ',(x*5/6,y*1/6),font,look=True),
            'cut':Font_Surface(f'本次同步所需异想体数目:{must_number}',(x*5/6,y*1/11),font_small),
            'rad':rad_screen(),
            'bs':bs(x,y,tick=255)}
    for name,item in dicts.items():item.name=name#重命名机制
    dicts['bs'].to_witer()#初始命令:亮屏
    for common in past_item:#如果某一部门存在异想体，则使对应显示
        if build[common]:dicts['pasts'].items[common].look=True

    def display(screen,mx,my):
        output=None
        for item in fundament.dicts.values():
            intput=None#检测初始化
            try:intput=item.display(screen,mx,my)
            except Exception:intput=item.display(screen)
            if intput!=None:output=intput#判断是否有反馈
        return output

## ---# 定义类&常量 #--- ##
class system:
    point=None#指向
    monse_key=None#鼠标指向
    type_val='common'#界面状态(还有一个core状态)
    movies=bgm('08_Neutral4',None)#载入音乐
    choose_dicts={}#异想体字典
    
    @staticmethod
    def set_dicts(past, obj):
        # 如果已存在，删除
        for key, value in list(system.choose_dicts.items()):
            if value == (past, obj):
                del system.choose_dicts[key]
                return
            
        number = 0# 不存在则添加，找到最小可用编号
        while number in system.choose_dicts:number += 1
        system.choose_dicts[number] = (past, obj)

    @staticmethod
    def give_song_name():
        output = []
        rect=[]
        for past, obj in system.choose_dicts.values():
            output.append(build[past][int(obj)].get('song'))#歌曲
            rect.append((past,obj))#坐标
        if system.type_val=='core':return output,rect,system.point#核心抑制的部门
        else:return output,rect
    
def ui(screen,screen_mode):
    mx,my = pygame.mouse.get_pos()#定位鼠标位置 用于碰撞判定
    monse_key=None#初始化光标指示

    '''元素'''
    monse_key=fundament.display(screen,mx,my)

    # --- 事件处理 ---#
    '''基础判定'''
    if system.monse_key != monse_key and monse_key!=None: #发声模块
        if system.type_val=='common':#在常规模式下，才会有效
        #前段判定光标状态改变，后段判断从无对象到有对象
            play_se('choose',SOUND_LINES)#后续存入monse_key
        
    '''事件判定'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:#退出事件
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:#按键&按下类事件判定
            if monse_key=='go'and event.button==1:
                play_se('key',SOUND_LINES)
                if len(system.give_song_name()[0])>=must_number or system.type_val=='core':
                    global build#全局定义，用于局部赋值(不知道为什么，但还是不要动了)
                    build=del_color(build)#反馈没有color的build
                    player.information=system.give_song_name()#获得反馈的歌名元组套列表&核心抑制
                    load_auido(player,build,thing)#保存
                    screen_mode='working'#跳转

            if monse_key in past_item and event.button==1:#对象点击逻辑
                if system.type_val=='common':#在核心抑制下无法切换部门
                    play_se('key',SOUND_LINES)
                    if system.point==monse_key:system.point=None#如果为重复点击则消除锁定
                    else:system.point=monse_key#否则将鼠标状态存入point
            
            if monse_key in ['key_on','key_off'] and event.button==1:#按下核心抑制按钮
                play_se('key',SOUND_LINES)
                core_item=['key_on','key_off']#取得核心按钮对象
                item=fundament.dicts['core_key']#载入核心按键
                
                item.point=core_item[1]if monse_key==core_item[0] else core_item[0]#指向取反
                system.type_val='core'if system.type_val=='common' else 'common'#状态取反
                
                build=del_color(build)#清空高光
                system.choose_dicts={}#清空字典
                system.movies=bgm('08_Neutral4',system.movies)#载入初始音乐

                if item.point=='key_on':
                    system.movies=bgm('09_Emergency1',system.movies)
                    for i in range(4):
                        build[system.point][i]['color']='light'#设置高光
                        system.set_dicts(system.point,str(i))#记录当前单元格的数据坐标

                fundament.dicts['total'].define()#更新线条
                for item in fundament.dicts['note'].items.values():item.define()#更新所有单元格
            
            if system.type_val=='common':#只能在常规模式下，选择异想体&调用资源
                if monse_key in ['0','1','2','3'] and event.button==1:
                    play_se('key',SOUND_LINES)
                
                    point=fundament.dicts['note'].items[monse_key].point#取出指向
                    if point=='information':#如果对应单元格指向信息

                        if build[system.point][int(monse_key)].get('color'):#如果颜色为高亮
                            del build[system.point][int(monse_key)]['color']#去除颜色
                        else:build[system.point][int(monse_key)]['color']='light'#否则颜色变为高亮

                        for item in fundament.dicts['note'].items.values():#更新所有单元格
                            item.define()#对某一对应单元格更新
                        system.set_dicts(system.point,monse_key)#记录当前单元格的数据坐标

                    elif point=='key':#如果对应单元格指向按键（key）
                        #如果没有信息(‘等级过低’没有互动,所以不会触发)
                        number=0
                        for item in build[system.point]:#计算安置的异想体数
                            if item['effect']:number+=1

                        player.information=(system.point,str(number))#拟造信息,用于text界面
                        build[system.point][int(monse_key)]['effect']=True#部署异想体

                        build=del_color(build)#去除color
                        load_auido(player,build,thing)#载入信息&部署
                        boost_auidos()#保存存档数据&备份

                        screen_mode='text'#跳转界面

                    else:pass#如果没有指向或者是cut(‘等级过低’没有互动,所以不会触发)
            
                elif monse_key in ['4','5','6','7'] and event.button==1:
                    play_se('key',SOUND_LINES)

                    index=int(monse_key)-4
                    item=fundament.dicts['note'].items[str(index)]#锁定对象
                    now_pebox=build[system.point][index]['pebox']#得到数据(数字)

                    build[system.point][index]['pebox']=min(100,now_pebox+player.energy)#导入energy
                    player.energy-=build[system.point][index]['pebox']-now_pebox#消耗energy

                    build=del_color(build)#去除高光
                    load_auido(player,build)#部分保存
                    boost_auidos()#载入备份

                    fundament.dicts['core_key'].define()#更新core
                    for item in fundament.dicts['note'].items.values():#更新所有单元格
                        item.define()#对某一对应单元格更新

    system.monse_key=monse_key#存入鼠标状态

    return screen_mode
