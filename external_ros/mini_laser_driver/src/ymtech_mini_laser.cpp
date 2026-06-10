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
 *  文件    : ymtech_mini_laser.c                                                                                                
 *  作者    : 妖米科技团队 (ymtech Team)                                                                                         
 *  版本    : V1.0                                                                                                             
 *  日期    : 2025-12-12                                                                                                       
 *  概要    : 妖米科技Mini-V1雷达驱动 - 基于状态机的非阻塞驱动                                                                        
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  设计要点:                                                                                                                  
 * 1. 使用状态机处理应答和数据接收，避免阻塞等待                                                                                     
 * 2. 应答包和数据包使用独立的解析器                                                                                               
 * 3. 自动切换工作模式，提高系统响应性                                                                                             
 * 4. 完善的错误处理和恢复机制                                                                                                                
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  版权声明: (c) 2025 妖米科技团队 - 保留所有权利                                                                                  
 *****************************************************************************************************************************/
#include "mini_laser_driver/ymtech_mini_laser.h"
#include <string.h>
#include <stdio.h>
#include <math.h>
#include <ros/ros.h>

#define YMTECH_mini_RX_BUFFER_SIZE    256
#define YMTECH_mini_TIMEOUT_MS        2000
#define YMTECH_mini_ACK_TIMEOUT_MS    500
#define YMTECH_mini_ANGLE_SCALE       64.0f

static const uint8_t s_start_ok_ack[] = 
    {0xA5, 0x5A, 0x50, 0x07, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xA9};
static const uint8_t s_start_err_ack[] = 
    {0xA5, 0x5A, 0x55, 0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xE9};
static const uint8_t s_stop_ok_ack[] = 
    {0xA5, 0x5A, 0x55, 0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xAD};
static const uint8_t s_stop_err_ack[] = 
    {0xA5, 0x5A, 0x55, 0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xE9};

static UART_TYPE_USE *s_mini_huart = NULL;
static uint8_t s_rx_buffer[YMTECH_mini_RX_BUFFER_SIZE];
static uint16_t s_rx_write_idx = 0;
static uint16_t s_rx_read_idx = 0;
static uint16_t s_mini_distance[360] = {0};
static uint8_t s_mini_intensity[360] = {0};

static uint8_t s_data_buffer[YMTECH_mini_RX_BUFFER_SIZE];
static uint16_t s_data_idx = 0;
static uint8_t s_data_state = 0;
static uint16_t s_data_expected_len = 0;
static uint8_t s_data_ready = 0;


static uint8_t s_ack_buffer[20];
static uint8_t s_ack_idx = 0;
static uint8_t s_ack_state = 0;
static uint8_t s_ack_expected_len = 0;

uint16_t ymtech_mini_distance[360] = {0};
uint8_t ymtech_mini_intensity[360] = {0};
ymtech_mini_Control_t ymtech_mini_ctrl = {
    .state = YMTECH_mini_STATE_UNINIT,
    .mode = YMTECH_mini_MODE_IDLE,
    .frame_count = 0,
    .bag_count = 0,
    .error_count = 0,
    .checksum_error = 0,
    .scanning_freq = 10,
    .is_connected = 0,
    .last_rx_time = 0,
    .ack_timeout = 0,
    .expecting_ack = 0,
    .ack_type = 0
};

void ymtech_mini_Init(UART_TYPE_USE *huart)
{
    if (huart == NULL) {
        DebugPrintf("[ymtech_mini] 错误: UART句柄为空\r\n");
        return;
    }
    
    s_mini_huart = huart;
    
    memset(s_mini_distance, 0, sizeof(s_mini_distance));
    memset(ymtech_mini_distance, 0, sizeof(ymtech_mini_distance));
    memset(s_mini_intensity, 0, sizeof(s_mini_intensity));
    memset(ymtech_mini_intensity, 0, sizeof(ymtech_mini_intensity));
    memset(&ymtech_mini_ctrl, 0, sizeof(ymtech_mini_ctrl));
    ymtech_mini_ctrl.state = YMTECH_mini_STATE_IDLE;
    ymtech_mini_ctrl.mode = YMTECH_mini_MODE_IDLE;
    ymtech_mini_ctrl.scanning_freq = 10;
    
    s_data_state = 0;
    s_data_idx = 0;
    s_data_expected_len = 0;
    s_data_ready = 0;
    
    s_ack_state = 0;
    s_ack_idx = 0;
    s_ack_expected_len = 0;
    
    if (UART_Receive_IT_USE(s_mini_huart, &s_rx_buffer[s_rx_write_idx], 1) != HAL_OK) {
        DebugPrintf("[ymtech_mini] 错误: 无法启动UART接收\r\n");
        ymtech_mini_ctrl.state = YMTECH_mini_STATE_ERROR;
        return;
    }
    
    DebugPrintf("[ymtech_mini] COIN-mini雷达模块初始化成功\r\n");
    DebugPrintf("[ymtech_mini] 协议版本: V1.0, 固定转速: 10Hz\r\n");
    DebugPrintf("[ymtech_mini] 工作模式: 空闲\r\n");

    DebugPrintf("buff = %ld \r\n",&s_rx_buffer[0]);
}

uint8_t ymtech_mini_StartScan(void)
{
    uint8_t start_cmd[] = YMTECH_mini_START_CMD;
    
    if (s_mini_huart == NULL) {
        DebugPrintf("[ymtech_mini] 错误: 雷达未初始化\r\n");
        return 0;
    }
    
    if (ymtech_mini_ctrl.state == YMTECH_mini_STATE_SCANNING) {
        DebugPrintf("[ymtech_mini] 雷达已经在扫描中\r\n");
        return 1;
    }
    
    ymtech_mini_ctrl.state = YMTECH_mini_STATE_STARTING;
    
    /* 发送启动指令 */
    if (UART_Transmit_USE(s_mini_huart, start_cmd, sizeof(start_cmd), 100) != HAL_OK) {
        DebugPrintf("[ymtech_mini] 错误: 启动指令发送失败\r\n");
        return 0;
    }

    
    DebugPrintf("[ymtech_mini] 启动指令已发送，切换到应答模式\r\n");
    
    return 1;
}

uint8_t ymtech_mini_StopScan(void)
{
    uint8_t stop_cmd[] = YMTECH_mini_STOP_CMD;
    
    if (s_mini_huart == NULL) {
        return 0;
    }
    
	if (ymtech_mini_ctrl.mode != YMTECH_mini_MODE_DATA) {
        DebugPrintf("[ymtech_mini] 雷达未开启\r\n");
        return 0;
    }
    
    ymtech_mini_ctrl.state = YMTECH_mini_STATE_STOPPING;
    
    if (UART_Transmit_USE(s_mini_huart, stop_cmd, sizeof(stop_cmd), 100) != HAL_OK) {
        DebugPrintf("[ymtech_mini] 错误: 停止指令发送失败\r\n");
        return 0;
    }
    
    DebugPrintf("[ymtech_mini] 停止指令已发送，切换到应答模式\r\n");
    
    return 1;
}


void ymtech_mini_ProcessData(uint8_t rx_byte)
{
    switch (s_data_state) {
        case 0: 
            if (rx_byte == YMTECH_mini_HEADER1) {
                s_data_buffer[0] = rx_byte;
                s_data_idx = 1;
                s_data_state = 1;
            }
            break;
            
        case 1: 
            if (rx_byte == YMTECH_mini_HEADER2) {
                s_data_buffer[1] = rx_byte;
                s_data_idx = 2;
                s_data_state = 2;
            } else if (rx_byte == YMTECH_mini_HEADER1) {
                s_data_buffer[0] = rx_byte;
                s_data_idx = 1;
                s_data_state = 1;
            }
            else{
               
                s_data_state = 0;
                s_data_idx = 0;
            }
            break;
            
        case 2: 
            if (s_data_idx < sizeof(s_data_buffer)) {
                s_data_buffer[s_data_idx++] = rx_byte;
            }
            
            if (s_data_idx == 4) {
                uint8_t LSN = s_data_buffer[3];
                if (LSN < 1) { 
                    ymtech_mini_ctrl.error_count++;
                    DebugPrintf("[ymtech_mini] 错误: LSN非法 %d\r\n", LSN);
                    s_data_state = 0;
                    s_data_idx = 0;
                    break;
                }
                s_data_expected_len = 10 + LSN * 2;
                
                if (s_data_expected_len > sizeof(s_data_buffer) || 
                    (s_data_expected_len - 10) % 2 != 0) { 
                    ymtech_mini_ctrl.error_count++;
                    DebugPrintf("[ymtech_mini] 错误: 帧长度非法 %d > %ld 或非10+3×n\r\n", 
                          s_data_expected_len, sizeof(s_data_buffer));
                    s_data_state = 0;
                    s_data_idx = 0;
                    break;
                }
            }
            
            if (s_data_idx >= s_data_expected_len && s_data_expected_len > 0) {
                if (s_data_expected_len < 10 || (s_data_expected_len - 10) % 2 != 0) {
                    ymtech_mini_ctrl.error_count++;
                    DebugPrintf("[ymtech_mini] 错误: 接收完成但长度非法 %d\r\n", s_data_expected_len);
                    s_data_state = 0;
                    s_data_idx = 0;
                    break;
                }
                s_data_ready = 1;
                
                if (ymtech_mini_ParseDataFrame(s_data_buffer, s_data_idx)) {
                    ymtech_mini_ctrl.frame_count++;
                } else {
                    ymtech_mini_ctrl.error_count++;
                }
                
                s_data_state = 0;
                s_data_idx = 0;
            }
            break;
            
        default:
            s_data_state = 0;
            s_data_idx = 0;
            break;
    }
}



void ymtech_mini_UART_RxCpltCallback(UART_TYPE_USE *huart)
{
    uint8_t rx_byte;
    
    if (huart != s_mini_huart) {
        return;
    }
    
    rx_byte = s_rx_buffer[s_rx_write_idx++];
	if(s_rx_write_idx >= YMTECH_mini_RX_BUFFER_SIZE) s_rx_write_idx = 0;
    
    ymtech_mini_ctrl.last_rx_time = HAL_GetTick();
    
    switch (ymtech_mini_ctrl.mode) {
            
        case YMTECH_mini_MODE_DATA:
            ymtech_mini_ProcessData(rx_byte);
            break;
            
        case YMTECH_mini_MODE_IDLE:
        default:
            {
                ymtech_mini_ProcessData(rx_byte);
            }
            break;
    }
    
    UART_Receive_IT_USE(s_mini_huart, &s_rx_buffer[s_rx_write_idx], 1);
}


static float AngCorrecti0(int16_t distancei)
{
    return 0;
    return (distancei)?(atanf(19.16*(distancei-90.15)/(90.15*distancei)) * 180 / 3.1415926f):0;
}
static float AngCorrecti(int16_t distancei)
{
    if (distancei == 0) return 0;
    return atanf(19.16*(distancei-90.15)/(90.15*distancei)) * 180 / 3.1415926f;
}


uint8_t ymtech_mini_ParseDataFrame(uint8_t *data, uint16_t len)
{
    if (len < 10) {
        return 0;
    }
    
    uint8_t header1 = data[0];
    uint8_t header2 = data[1];
    uint8_t M_T = data[2];
    uint8_t LSN = data[3];
    uint16_t FSA = data[4] | (data[5] << 8);  
    uint16_t LSA = data[6] | (data[7] << 8);  
    uint16_t CS = data[8] | (data[9] << 8);
    
    uint8_t packet_type = M_T & 0x01;
    uint8_t scan_freq = (M_T & 0xFE) >> 1;

    if (LSN > YMTECH_mini_MAX_POINTS) {
        return 0;
    }

    uint16_t expected_len = 10 + LSN * 2;
    if (len < expected_len) {
        return 0;
    }
    
    uint16_t calc_cs = ymtech_mini_CalculateChecksum(data, LSN);

    if (calc_cs != CS) {
        ymtech_mini_ctrl.checksum_error++;
        return 0;
    }
    
    if (packet_type == YMTECH_mini_PACKET_START) {
        if (LSN == 1) {
            uint8_t *point = &data[10];
            uint16_t raw = point[0] | (point[1] << 8);
            uint16_t distance = raw >> 2;        
            uint16_t intensity = raw & 0x03;       
            
            ymtech_mini_ctrl.scanning_freq = scan_freq;
        }
        return 1;
    }
		
    if (LSN <= 1)
    {
        ymtech_mini_ctrl.checksum_error++;
        return 0;
    }
    
    uint16_t FirstSampleAngle = FSA >> 1;  
    uint16_t LastSampleAngle = LSA >> 1;   
    static float IntervalSampleAngle_LastPackage = 0.0f;  
    float IntervalSampleAngle = 0.0f;

    if (LastSampleAngle < FirstSampleAngle)
    {
        if ((FirstSampleAngle > 270 * 64) && (LastSampleAngle < 90 * 64))
        {
            IntervalSampleAngle = (float)((360 * 64 + LastSampleAngle - FirstSampleAngle) / 
                                                      ((LSN - 1) * 1.0));
            IntervalSampleAngle_LastPackage = IntervalSampleAngle;
        }
        else
        {
            IntervalSampleAngle = IntervalSampleAngle_LastPackage;
        }
    }
    else
    {
        IntervalSampleAngle = (float)((LastSampleAngle - FirstSampleAngle) / 
                                                  ((LSN - 1) * 1.0));
        IntervalSampleAngle_LastPackage = IntervalSampleAngle;
    }
    
    static float lastangle_end = 0.0f;
    static uint16_t lastangle_endid = 0;
    
    for (uint8_t index = 0; index < LSN; index++) {

        uint8_t *point = &data[10 + index * 2];

        uint16_t raw = point[0] | (point[1] << 8);
        uint16_t distance = raw >> 2;     
        uint16_t intensity = raw & 0x03;     

        int32_t AngleCorrectForDistance = 0;
        if (distance != 0)
        {
            AngleCorrectForDistance = (int32_t)(atan(19.16*(distance-90.15)/(90.15*distance)) * 64);
        }
        
        float sampleAngle = IntervalSampleAngle * index;  
        int32_t current_angle_q6 = FirstSampleAngle + sampleAngle + AngleCorrectForDistance;
        
        if (current_angle_q6 < 0)
        {
            current_angle_q6 += 23040;  
        }
        else if (current_angle_q6 > 23040)
        {
            current_angle_q6 -= 23040;
        }
        
        int16_t angle_idx = (int16_t)(current_angle_q6 / 64.0f + 0.5f);
        angle_idx %= 360;
        if (angle_idx >= 360) 
        {
            angle_idx -= 360;
        }
        else if (angle_idx < 0) 
        {
            angle_idx += 360;
        }
        s_mini_distance[angle_idx] = distance;
        s_mini_intensity[angle_idx] = intensity;
    }
    
    lastangle_end = (float)LastSampleAngle / 64.0f;
    lastangle_endid = (int16_t)(lastangle_end + 0.5f);
    if (lastangle_end > 355.0f)
    {
        memcpy(ymtech_mini_distance, s_mini_distance, sizeof(s_mini_distance));
        memcpy(ymtech_mini_intensity, s_mini_intensity, sizeof(s_mini_intensity));
        memset(&s_mini_distance[0], 0, sizeof(s_mini_distance));
        memset(&s_mini_intensity[0], 0, sizeof(s_mini_intensity));
        ymtech_mini_ctrl.bag_count++;
    }

    return 1;
}

uint16_t ymtech_mini_CalculateChecksum(uint8_t *data, uint8_t LSN)
{
    uint16_t checksum = 0x55AA;   

    uint16_t MT_LSN = data[2] + (data[3] << 8); 
    uint16_t FSA = data[4] + (data[5] << 8);   
    uint16_t LSA = data[6] + (data[7] << 8);  

    checksum ^= FSA;               
    checksum ^= MT_LSN;           
    checksum ^= LSA;          
         
    for (int i = 0; i < LSN; i++)
    {
        uint8_t *point = &data[10 + i * 2];
        checksum ^= (point[0] | (point[1] << 8));
    }

    return checksum;
}


uint16_t ymtech_mini_GetDistance(uint16_t angle)
{
    return ymtech_mini_distance[angle%360];
}

uint8_t ymtech_mini_GetIntensity(uint16_t angle)
{
    return ymtech_mini_intensity[angle%360];
}

uint8_t ymtech_mini_IsDataReady(void)
{
    static uint32_t  bag_count_lst = 0;
    uint8_t result = (ymtech_mini_ctrl.bag_count != bag_count_lst);
    bag_count_lst = ymtech_mini_ctrl.bag_count;

    if(ymtech_mini_ctrl.bag_count < 10)
        result = 0;

    return result;
}

void ymtech_mini_DebugPrintfInfo(void)
{
    DebugPrintf("=== COIN-mini雷达状态 ===\r\n");
    
    DebugPrintf("状态: ");
    switch (ymtech_mini_ctrl.state) {
        case YMTECH_mini_STATE_UNINIT: DebugPrintf("未初始化"); break;
        case YMTECH_mini_STATE_IDLE: DebugPrintf("空闲"); break;
        case YMTECH_mini_STATE_STARTING: DebugPrintf("启动中"); break;
        case YMTECH_mini_STATE_SCANNING: DebugPrintf("扫描中"); break;
        case YMTECH_mini_STATE_STOPPING: DebugPrintf("停止中"); break;
        case YMTECH_mini_STATE_ERROR: DebugPrintf("错误"); break;
    }
    DebugPrintf("\r\n");
    
    DebugPrintf("模式: ");
    switch (ymtech_mini_ctrl.mode) {
        case YMTECH_mini_MODE_IDLE: DebugPrintf("空闲"); break;
        case YMTECH_mini_MODE_WAIT_ACK: DebugPrintf("等待应答"); break;
        case YMTECH_mini_MODE_DATA: DebugPrintf("数据接收"); break;
    }
    DebugPrintf("\r\n");
    
    DebugPrintf("连接: %s\r\n", ymtech_mini_ctrl.is_connected ? "是" : "否");
    DebugPrintf("总帧数: %u\r\n", (uint32_t)ymtech_mini_ctrl.frame_count);
    DebugPrintf("错误计数: %u\r\n", (uint32_t)ymtech_mini_ctrl.error_count);
    DebugPrintf("校验错误: %u\r\n", (uint32_t)ymtech_mini_ctrl.checksum_error);
    DebugPrintf("扫描频率: %.1f Hz\r\n", ymtech_mini_ctrl.scanning_freq/10.0f);
    
    if (ymtech_mini_ctrl.expecting_ack) {
        DebugPrintf("等待应答: %s, 超时: %u\r\n", 
               ymtech_mini_ctrl.ack_type == 0 ? "启动" : "停止",
               ymtech_mini_ctrl.ack_timeout - HAL_GetTick());
    }
    
    uint16_t front_dist = ymtech_mini_GetDistance(0);
    if (front_dist > 0) {
        DebugPrintf("前方(0°)距离: %dmm\r\n", (uint32_t)front_dist);
    }
    
    DebugPrintf("======================\r\n");
}

void ymtech_mini_UART_ErrorCallback(UART_TYPE_USE *huart)
{
    if (huart == s_mini_huart) {
        ymtech_mini_ctrl.state = YMTECH_mini_STATE_ERROR;
        ymtech_mini_ctrl.error_count++;
        
        __HAL_UART_CLEAR_FLAG(huart, UART_FLAG_PE | UART_FLAG_FE | 
                                     UART_FLAG_NE | UART_FLAG_ORE);
        UART_Receive_IT_USE(s_mini_huart, &s_rx_buffer[s_rx_write_idx], 1);
    }
}

/********************* (C) 妖米科技 (YAOMI Technology) - COIN-mini驱动 *********************/
