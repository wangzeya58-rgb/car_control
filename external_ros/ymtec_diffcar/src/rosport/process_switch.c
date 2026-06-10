#include "./usb_process.h"

#include <string.h>
extern ROS_Odometry_t my_ROS_Odometry;
uint8_t updateROSvalue = 0;


void process_switch(DataPacket_Header* header,uint8_t* data)
{
    switch (CMD_CLEAR_SLAVE(header->cmd_or_data))                                                                                                                                                                                                              
    {
    case usbdata_ymtech_diffCar:
        if (header->packLen == sizeof(my_ROS_Odometry))
        {
			updateROSvalue = 1;
			memcpy(&my_ROS_Odometry,data,sizeof(my_ROS_Odometry));
						
	
        }
        break;
    default:
        break;
    }  
}



