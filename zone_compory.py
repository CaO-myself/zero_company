import pygame
import sys
import os
import importlib
from pathlib import Path
path=Path(__file__).resolve().parent#获取当前脚本所在的文件夹的绝对路径

# --- 预设dicts函数 ---#
from python import dicts

### --- pygame ---###
pygame.init()#创建&初始化pygame
pygame.mixer.init()#创建混音器
clock = pygame.time.Clock()#创建时间
FPS=60#设置帧率

# --- 窗口 ---#
screen_mode=None#设置初始界面
save_setting=dicts.save_setting()#读取setting
screen=pygame.display.set_mode(*save_setting.now_mode)#载入now_mode作为size
pygame.display.set_icon(pygame.image.load(path/'images'/'zone_compory_logo.png'))#加载并设置自定义图标
pygame.display.set_caption('代号:源公司')#设定窗口名字

#--- 水印处理 --- #
from python.dicts import watermark#载入水印

# --- logo判定 ---#
if not os.path.exists(path/'data'/'logo.dat'):screen_mode='logo'#设置初始界面为logo界面
if screen_mode=='logo':
    tick=0  #主界面切换的时间重置
    log_img = dicts.load_image("log.ppm")#加载图片,默认大小
    log_img_rect = log_img.get_rect()#建立矩形区域
    log_img_rect.center = screen.get_rect().center#建立矩形区域的,同时设置区域
    # --- 运行 ---#
    while tick<=360:
        screen.fill((0,0,0))#背景：优先
        log_img.set_alpha(int(17 * (tick-60) * (240 - (tick-60)) / 720))
        screen.blit(log_img,log_img_rect)
        tick+=1
        # --- 更新结算 ---#
        watermark(screen)
        pygame.display.flip()
        clock.tick(FPS)

#--- 光标处理 ---#
monse=pygame.image.load(path/'images'/'monse.png').convert_alpha()#载入鼠标图像
pygame.mouse.set_visible(False) #隐藏系统光标
monse_key=None  #重置光标状态&建立指示变量

screen_mode='main'  #设置初始界面为主界面

#####---# 正式运行 #---#####
while True:
    '''#########################################'''
    if screen_mode=='main':
        tick=0  #主界面切换的时间重置

        # --- 声明(重载)ui函数 ---#
        if'python.ui.main'in sys.modules:importlib.reload(main_ui)
        else:import python.ui.main as main_ui

    while screen_mode=='main':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=main_ui.ui(screen,screen_mode,tick)

        # --- 更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='setting':
        tick=0  #主界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.setting'in sys.modules:importlib.reload(setting_ui)
        else:import python.ui.setting as setting_ui

    while screen_mode=='setting':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=setting_ui.ui(screen,screen_mode)

        # --- 更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='loading':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.loading'in sys.modules:importlib.reload(loading_ui)
        else:import python.ui.loading as loading_ui

    while screen_mode=='loading':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=loading_ui.ui(screen,screen_mode,tick)
                    
        # --- 更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='text':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.text'in sys.modules:importlib.reload(text_ui)
        else:import python.ui.text as text_ui

    while screen_mode=='text':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=text_ui.ui(screen,screen_mode)
                    
        # --- 更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='choose':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.choose'in sys.modules:importlib.reload(choose_ui)
        else:import python.ui.choose as choose_ui

    while screen_mode=='choose':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=choose_ui.ui(screen,screen_mode)

        # --- 更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='building':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.building'in sys.modules:importlib.reload(building_ui)
        else:import python.ui.building as building_ui

    while screen_mode=='building':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=building_ui.ui(screen,screen_mode)

        # --- 光标描绘&更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)
    '''#########################################'''
    if screen_mode=='work':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.work'in sys.modules:importlib.reload(work_ui)
        else:import python.ui.work as work_ui

    while screen_mode=='work':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=work_ui.ui(screen,screen_mode)

        # --- 光标描绘&更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()   
        clock.tick(FPS)

    '''#########################################'''
    if screen_mode=='working':
        tick=0  #设置界面切换的时间重置

        # --- 声明ui函数 ---#
        if'python.ui.working'in sys.modules:importlib.reload(working_ui)
        else:import python.ui.working as working_ui

    while screen_mode=='working':
        # --- 背景 ---#
        screen.fill((10,10,15))

        ### ---# 运行 #--- ###
        screen_mode=working_ui.ui(screen,screen_mode)

        # --- 光标描绘&更新结算 ---#
        watermark(screen)
        dicts.monse(screen,monse)
        tick+=1
        pygame.display.flip()
        clock.tick(FPS)
        
    '''#########################################'''
