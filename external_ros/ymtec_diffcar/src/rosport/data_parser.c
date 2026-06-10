
#include "./usb_process.h"


uint8_t USART_ENABLE_FLG = 0;

void DataPacket_Process(uint8_t* packet, uint32_t length)
{
    DataPacket_Header* header = (DataPacket_Header*)packet;
    
    if (length != (sizeof(DataPacket_Header) + header->packLen))
    {
        return;
    }

    if (!CMD_IS_SLAVE(header->cmd_or_data))
    {
        return;
    }

    uint8_t* data = packet + sizeof(DataPacket_Header);

    if (header->switchChannel == usbdata_Self)
    {
        process_switch(header,data);
    }
}

DataPacketCallback  processSerialBytes_callback = DataPacket_Process;

