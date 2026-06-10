#ifndef USB_PROCESS_H
#define USB_PROCESS_H

#include <stdint.h>
typedef enum
{
    usbdata_Self = 0,    
	
}usbdata_state;

typedef enum
{
  
	usbdata_ymtech_diffCar = 0x20,
	
}usbdata_cmd_data_type;


#pragma pack(1)

typedef struct 
{
    uint8_t switchChannel; 
    uint8_t cmd_or_data; 
    uint16_t packLen; 
}DataPacket_Header;

#define CMD_IS_MASTER(cmd)   (cmd&0x80)
#define CMD_SET_MASTER(cmd)   (cmd|0x80)
#define CMD_IS_SLAVE(cmd)   (!CMD_IS_MASTER(cmd))
#define CMD_SET_SLAVE(cmd)   (cmd&(~0x80))
#define CMD_CLEAR_MASTER(cmd)   (cmd&(~0x80))
#define CMD_CLEAR_SLAVE(cmd)   (cmd)



#define MAX_BUFFER_SIZE  (2*1024)
#define MAX_BAG_BUFFER_SIZE  (1*1024)


typedef void (*DataPacketCallback)(uint8_t* packet, uint32_t length);

extern DataPacketCallback  processSerialBytes_callback;
uint8_t __is__USB_Sending();
extern uint8_t updateROSvalue;

void processSerialBytes(uint8_t *serialBuffer, uint32_t bufferLength);
uint8_t* packData_staticBuffer(DataPacket_Header* header,uint8_t *data,uint16_t* outPacklen);


typedef struct{
    float linear_x; // 前进后退速度，m/s，正=前，负=后
    float angular_z;// 旋转角速度，rad/s，正=左转，负=右转
	
}ROS_DiffCar_t;

typedef struct{
    float pos_x;  
    float pos_y;
    float ori_z; 
    float ori_w; 
    float linear_x;
    float angular_z;
}ROS_Odometry_t;


void USB_ProcessData_Pre(void);
void USB_ProcessData_Switch(void);
void send_to_ros_master(void);

void SaveByteToBuff(uint8_t data);


#pragma pack()

void process_switch(DataPacket_Header* header,uint8_t* data);

#endif
