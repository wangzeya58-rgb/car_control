#include <stdint.h>
#include <string.h>

#include "./usb_process.h"

uint8_t USB_Buff[MAX_BUFFER_SIZE+4];
uint16_t curBuffId = 0,processId = 0;
void SaveToBuff(uint8_t* src,uint32_t len)
{
    if(len < MAX_BUFFER_SIZE)
    {
        uint32_t endId = curBuffId + len;
        if(endId < MAX_BUFFER_SIZE)
        {
            memcpy(&USB_Buff[curBuffId],src,len);
        }
        else
        {
            int len0 = MAX_BUFFER_SIZE-curBuffId;
            memcpy(&USB_Buff[curBuffId],src,len0);
            endId -= MAX_BUFFER_SIZE;

            if(endId)
            {
                memcpy(&USB_Buff[0],&src[len0],endId);
            }
        }
        curBuffId = endId;
    }
}


uint16_t Add_Buff_Len = 0;
uint8_t Add_Byte_Buff[MAX_BUFFER_SIZE+4]; //


void USB_ProcessData_Pre()
{
    volatile int nowId = curBuffId; 
    if (Add_Buff_Len != 0)
        return;

    int size = nowId-processId;
    if (size > 0)
    {
        memcpy(&Add_Byte_Buff[0],&USB_Buff[processId],size);
        Add_Buff_Len = size;
    }
    else if (size < 0)
    {
        int len0 = MAX_BUFFER_SIZE-processId;
        memcpy(&Add_Byte_Buff[0],&USB_Buff[processId],len0);

        if(nowId != 0)
        {
            memcpy(&Add_Byte_Buff[len0],&USB_Buff[0],nowId);
        }
        Add_Buff_Len = len0 + nowId;
    }
    processId = nowId;
}


extern uint8_t usb_need_Back2PC(void);
uint8_t usb_need_Back2PC()
{
    return 0;
}

void USB_ProcessData_Switch()
{
    if(Add_Buff_Len != 0)
    {
        processSerialBytes(&Add_Byte_Buff[0], Add_Buff_Len);
        Add_Buff_Len = 0;
    }
}
