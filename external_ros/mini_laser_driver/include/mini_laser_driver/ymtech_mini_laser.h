/**
  ******************************************************************************
  * @文件    ymtech_mini_laser.h
  * @作者    妖米科技团队 (ymtech Team)
  * @版本    V1.0 (COIN-mini专用)
  * @日期    {cur_date}
  * @概要    妖米科技 - COIN-mini激光雷达驱动模块 (严格遵循V1.0协议)
  * 
  * @版权    版权所有 (c) {cur_date} 妖米科技 (YAOMI Technology)
  * @官网    http://www.yaomi-tech.com
  * @淘宝    https://yaomi-tech.taobao.com
  * @B站     妖米猫人
  * @说明    本代码严格遵循COIN-mini V1.0协议，适用于COIN-mini激光雷达
  ******************************************************************************
  */

#ifndef __YMTECH_mini_LASER_H
#define __YMTECH_mini_LASER_H


// ROS/Linux 适配
#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stdio.h>

#define UART_TYPE_USE         int

#define UART_Receive_IT_USE   mini_ros_uart_receive_it   
#define UART_Transmit_USE     mini_ros_uart_transmit    

#ifndef HAL_OK
#define HAL_OK                0
#endif

#ifndef HAL_ERROR
#define HAL_ERROR             -1
#endif

#define HAL_GetTick()  mini_ros_get_tick()
#define __HAL_UART_CLEAR_FLAG(xxx,...)

#define DebugPrintf(...)     do{printf(__VA_ARGS__);}while(0)

#define YMTECH_mini_HEADER1          0xAA
#define YMTECH_mini_HEADER2          0x55
#define YMTECH_mini_ACK_HEADER1      0xA5
#define YMTECH_mini_ACK_HEADER2      0x5A
#define YMTECH_mini_START_CMD        {0xAA, 0x55, 0xF0, 0x0F}
#define YMTECH_mini_STOP_CMD         {0xAA, 0x55, 0xF5, 0x0A}
#define YMTECH_mini_MAX_POINTS       25
#define YMTECH_mini_FRAME_HEADER_LEN 10     
#define YMTECH_mini_POINT_DATA_LEN   3      

#define YMTECH_mini_ACK_START_OK_LEN     12
#define YMTECH_mini_ACK_START_ERR_LEN    12
#define YMTECH_mini_ACK_STOP_OK_LEN      13
#define YMTECH_mini_ACK_STOP_ERR_LEN     13

typedef enum {
    YMTECH_mini_MODE_IDLE = 0,      
    YMTECH_mini_MODE_WAIT_ACK,     
    YMTECH_mini_MODE_DATA      
} ymtech_mini_Mode_t;

typedef enum {
    YMTECH_mini_STATE_UNINIT = 0,   
    YMTECH_mini_STATE_IDLE,         
    YMTECH_mini_STATE_STARTING,    
    YMTECH_mini_STATE_SCANNING,    
    YMTECH_mini_STATE_STOPPING,   
    YMTECH_mini_STATE_ERROR      
} ymtech_mini_State_t;

typedef enum {
    YMTECH_mini_PACKET_CLOUD = 0,   
    YMTECH_mini_PACKET_START = 1    
} ymtech_mini_PacketType_t;

typedef struct {
    uint16_t distance;             
    uint8_t intensity;           
    uint8_t high_reflection;       
    float angle;                 
} ymtech_mini_Point_t;

typedef struct {
    uint8_t header[2];         
    uint8_t M_T;               
    uint8_t LSN;               
    uint16_t FSA;               
    uint16_t LSA;              
    uint16_t CS;                
    ymtech_mini_Point_t points[YMTECH_mini_MAX_POINTS]; 
    ymtech_mini_PacketType_t type; 
    uint8_t scan_freq;            
    uint8_t checksum_valid;       
} ymtech_mini_Frame_t;

typedef struct {
    ymtech_mini_State_t state;  
    ymtech_mini_Mode_t mode;        
    uint32_t frame_count;        
    uint32_t bag_count;           
    uint32_t error_count;       
    uint32_t checksum_error;       
    uint8_t scanning_freq;        
    uint8_t is_connected;         
    uint32_t last_rx_time;      
    uint32_t ack_timeout;       
    uint8_t expecting_ack;       
    uint8_t ack_type;              
} ymtech_mini_Control_t;

/* 全局变量声明 */
extern uint16_t ymtech_mini_distance[360];      
extern uint8_t ymtech_mini_intensity[360];      
extern ymtech_mini_Control_t ymtech_mini_ctrl;    

void ymtech_mini_Init(UART_TYPE_USE *huart);
void ymtech_mini_DeInit(void);
uint8_t ymtech_mini_CheckConnection(void);

uint8_t ymtech_mini_StartScan(void);
uint8_t ymtech_mini_StopScan(void);

void ymtech_mini_ProcessData(uint8_t rx_byte);
void ymtech_mini_ProcessAck(uint8_t rx_byte);
uint8_t ymtech_mini_ParseDataFrame(uint8_t *data, uint16_t len);
uint16_t ymtech_mini_CalculateChecksum(uint8_t *data, uint8_t LSN);


uint8_t ymtech_mini_IsDataReady(void);
uint16_t ymtech_mini_GetDistance(uint16_t angle);
uint8_t ymtech_mini_GetIntensity(uint16_t angle);


void ymtech_mini_GetStatusString(char *buffer, uint16_t buffer_size);
void ymtech_mini_DebugPrintfInfo(void);


void ymtech_mini_UART_RxCpltCallback(UART_TYPE_USE *huart);
void ymtech_mini_UART_ErrorCallback(UART_TYPE_USE *huart);

uint32_t mini_ros_get_tick(void);
int mini_ros_uart_receive_it(int* fd, uint8_t *data, uint16_t size);
int mini_ros_uart_transmit(int* fd, uint8_t *data, uint16_t size, uint32_t timeout);
void mini_ros_uart_receive_data(uint8_t datav);

#ifdef __cplusplus
}
#endif

#endif /* __YMTECH_mini_LASER_H */

