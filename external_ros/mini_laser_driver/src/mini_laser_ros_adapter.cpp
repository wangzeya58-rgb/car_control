/******************************************************************************************************************************
 *                                __  __            __  ____     ______          __                                            
 *                                \ \/ /___ _____  /  |/  (_)   /_  __/__  _____/ /_                                           
 *                                 \  / __ `/ __ \/ /|_/ / /_____/ / / _ \/ ___/ __ \                                          
 *                                 / / /_/ / /_/ / /  / / /_____/ / /  __/ /__/ / / /                                          
 *                                /_/\__,_/\____/_/  /_/_/     /_/  \___/\___/_/ /_/                                           
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  B站     : (妖米猫人) https://space.bilibili.com/314022084                                                                   
 *  淘宝    : www.yaomi-tech.taobao.com                                                                                        
 *  官网    : www.yaomi-tech.com                                                                                               
 *  ========================================================================================================================== 
 *  文件    : mini_laser_ros_adapter.c                                                                                                
 *  作者    : 妖米科技团队 (ymtech Team)                                                                                         
 *  版本    : V1.0                                                                                                             
 *  日期    : 2025-12-16                                                                                                       
 *  概要    : 妖米科技Mini-V1雷达驱动 - ROS接口补齐                                                                        
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  设计要点:                                                                                                                  
 * 1. STM32单片机雷达程序移植到ROS下需要适配的额外函数                                                                                                               
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  版权声明: (c) 2025 妖米科技团队 - 保留所有权利                                                                                  
 *****************************************************************************************************************************/
#include "mini_laser_driver/ymtech_mini_laser.h"
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <termios.h>
#include <string.h>

uint32_t mini_ros_get_tick(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint32_t)(ts.tv_sec * 1000 + ts.tv_nsec / 1000000);
}

uint8_t * buffp = NULL;
int mini_ros_uart_receive_it(int* fd, uint8_t *data, uint16_t size)
{
    (void)fd;
    (void)data;
    (void)size;

    buffp = data;
    return 0;
}

void mini_ros_uart_receive_data(uint8_t datav)
{
    *buffp = datav;
}

int mini_ros_uart_transmit(int* fd, uint8_t *data, uint16_t size, uint32_t timeout)
{
    (void)timeout; 
    if (*fd < 0) return 1;
    
    ssize_t written = write(*fd, data, size);
    if (written != size) {
        return 1;
    }
    
    tcdrain(*fd);
    return 0;
}