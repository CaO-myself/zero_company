import pygame
from .dicts import load_image
from .dicts import load_bg

class Surface:#基类
    speed=2
    def __init__(self,rect):
        self.goal=rect
        self.rect=self.item.get_rect()
        self.rect.center=rect

    def movtion(self,goal,speed=speed):
        self.goal=goal
        self.speed=speed

    def display(self, screen):
        if self.look==True:
            screen.blit(self.item,self.rect)

            if self.goal!=self.rect.center:
                change=[int((self.goal[0]-self.rect.center[0])/self.speed),
                        int((self.goal[1]-self.rect.center[1])/self.speed)]

                if change[0] == 0 :
                    change[0]=self.goal[0]-self.rect.center[0] 
                if change[1] == 0 :
                    change[1]=self.goal[1]-self.rect.center[1] 

                self.rect.center=(self.rect.center[0]+change[0],self.rect.center[1]+change[1])

class Image_Surface(Surface):#图像对象
    def __init__(self,item,rect,look=True,name=None):
        self.item=load_image(f"{item}.png")
        self.speed=Surface.speed
        super().__init__(rect)
        self.goal=self.rect.center
        self.name=name
        self.look=look

class Font_Surface():#文字对象
    def __init__(self,text,rect,font,color=(255,255,255),look=True):
        self.center=rect
        self.font=font
        self.look=look
        self.color=color
        self.content=text
        self.alpha=255
        self.item=font.render(self.content, True, self.color)
        self.rect=self.item.get_rect(center=self.center)

    def set_content(self,content,center=True):#是否保留中央坐标
        #用方法修改content,避免直接修改属性导致的bug
        if not self.content:self.look=False#如果内容为None,则设置不可视化
        else:
            self.look=True#设置可视化
            if content!=self.content:
                self.content=content
                self.item=self.font.render(self.content,True,self.color)#更新渲染
                self.item.set_alpha(self.alpha)#透明度跟随
                if center:self.rect=self.item.get_rect(center=self.center)#更新内容尺寸&坐标
                else:self.rect.size=self.item.get_size()

    def set_color(self,color):
        if color!=self.color:
            self.color=color
            self.item=self.font.render(self.content,True,self.color)#更新渲染
    
    def set_alpha(self,alpha):
        if alpha!=self.alpha:
            self.alpha=alpha
            self.item.set_alpha(alpha)

    def set_rect(self,rect,center=True):#center代表是否说明rect是中央坐标
        if center:self.rect.center=rect
        else:self.rect.topleft=rect#左上角
        self.center=self.rect.center#更新中央坐标

    def display(self,screen):
        if self.look:screen.blit(self.item,self.rect)

class Font_Angle_Surface(Surface):#角度文字对象
    def __init__(self,text,rect,font,angle,color=(255,255,255),bg_color=None,look=True,name=None):
        self.content=text#载入文本内容
        self.bg_color=bg_color#载入背景
        self.font=font#载入字体
        self.color=color#载入颜色
        self.alpha=255#默认显示
        self.look=look#默认可视化
        self.name=name#默认没名字
        self.angle=angle#载入角度
        self.look=True#可视化

        item=font.render(text, True, color)#构建样式
        if bg_color:item.set_colorkey(bg_color)#如果需要背景...
        self.item=pygame.transform.rotate(item,angle)#构建角度实例
        self.rect=self.item.get_rect(center=rect)#构建矩形区域
    
    def set_content(self,content,center=True):#是否保留中央坐标
        if self.content!=content:
            self.content=content
            item=self.font.render(self.content,True,self.color)#构建样式
            if self.bg_color:item.set_colorkey(self.bg_color)#如果有背景...
            self.item=pygame.transform.rotate(item,self.angle)#构建角度实例
            if center:self.rect=self.item.get_rect(center=self.rect.center)#构建矩形区域
            else:self.rect.size=self.item.get_size()#仅改变尺寸
    
    def set_alpha(self,alpha):
        if self.alpha!=alpha:
            self.alpha=alpha
            self.item.set_alpha(self.alpha) 

    def display(self,screen):
        if self.look:screen.blit(self.item,self.rect)

class Key_Surface(Surface):#键位对象
    def __init__(self,text,rect,font,color=(255,255,255),key_color=(0,100,100),look=True,name=None):
        self.item=font.render(text, True, color)
        super().__init__(rect)
        self.key=pygame.Surface(self.item.get_rect().size)
        self.key.fill(key_color)
        self.speed=Surface.speed
        self.goal=self.rect.center
        self.look=look
        self.name=name
        
    def display(self,screen,mx,my):
        if self.look==True:
            if self.goal!=self.rect.center:
                change_x,change_y=[0,0]#初始化

                if self.goal[0]!=self.rect.centerx:#x方向
                    change_x=(self.goal[0]-self.rect.centerx)/self.speed
                    if change_x*change_x<1:self.rect.centerx=self.goal[0]
                    else:
                        if change_x>0:change_x=max(change_x,1)
                        elif change_x<0:change_x=min(change_x,-1)
                        self.rect.x=self.rect.x+change_x

                if self.goal[1]!=self.rect.centery:#y方向
                    change_y=(self.goal[1]-self.rect.centery)/self.speed
                    if change_y*change_y<1:self.rect.centery=self.goal[1]
                    else:
                        if change_y>0:change_y=max(change_y,1)
                        elif change_y<0:change_y=min(change_y,-1)
                        self.rect.y=self.rect.y+change_y
            
            if self.rect.collidepoint(mx, my):#碰撞判定，反馈self.name
                screen.blit(self.key,self.rect)
                screen.blit(self.item,self.rect)
                return self.name
            screen.blit(self.item,self.rect)

class Black_Screen:#黑屏对象
    def __init__(self,x,y,tick=0):
        self.item=pygame.Surface((x,y))
        self.item.fill((0,0,0))
        self.rect=self.item.get_rect()
        self.rect.center=(x/2,y/2)
        self.goal=tick
        self.tick=tick

    def to_witer(self):
        self.goal=0
    def to_black(self):
        self.goal=255

    def display(self,screen):
        self.item.set_alpha(self.tick)
        screen.blit(self.item,self.rect)
        if self.tick<self.goal:# 防止减过头,变成负数
            self.tick = min(self.goal,self.tick+3)
        if self.tick>self.goal:
            self.tick = max(self.goal,self.tick-3)

class Black_Ground:#背景对象
    def __init__(self,x,y,image_name):
        self.bg_img = load_bg(f'{image_name}.jpg',x,y)#加载背景
        self.bg_img_rect = self.bg_img.get_rect()#建立矩形区域
        self.bg_img_rect.center=(x/2,y/2)

    def display(self,screen):
        screen.blit(self.bg_img,self.bg_img_rect)

class Line_Surface:#线条对象
    def __init__(self,item,rect,color=(255,255,255),alpha=255,look=True):
        self.item=pygame.Surface((item))
        self.item.fill(color)
        self.color=color
        self.alpha=alpha
        self.item.set_alpha(alpha)
        self.rect=self.item.get_rect()
        self.rect.center=rect
        self.look=look
    
    def set_size(self,size,center=True):#是否保留中央坐标
        if self.rect.size!=size:#避免重复创建
            self.item=pygame.Surface(size)#创建之后是没有颜色的
            self.item.fill(self.color)#保留自己的颜色
            if center:self.rect=self.item.get_rect(center=self.rect.center)
            else:self.rect.size=self.item.get_size()#仅调整尺寸

    def set_alpha(self,alpha):
        if not self.alpha==alpha:
            self.alpha=alpha
            self.item.set_alpha(alpha)

    def set_color(self,color):
        if color!=self.color:
            self.color=color
            self.item.fill(color)

    def display(self,screen):
        if self.look:
            screen.blit(self.item,self.rect)

class Frame_Surface:
    def __init__(self, item, rect, inch, color=(0, 0, 0), frame_color=(255, 255, 255), look=True):
        self.look = look
        self.rect=pygame.Rect(rect[0],rect[1],0,0)
        self._last_center=self.rect.center#构建副本
        frame_item=(item[0]+inch,item[1]+inch)# 创建子元素
        self.items={'frame': Line_Surface(frame_item, self.rect.center, frame_color),
                    'surface': Line_Surface(item, self.rect.center, color)}
    
    def display(self,screen):
        if self.look:
            if  self.rect.center!=self._last_center:# ✅ 检测位置变化
                self._last_center=self.rect.center
                for item in self.items.values():# 更新所有子元素位置
                    item.rect.center=self.rect.center# ✅ 传递元组

            for item in self.items.values():# 渲染所有子元素
                if hasattr(item, 'display'):
                    item.display(screen)
