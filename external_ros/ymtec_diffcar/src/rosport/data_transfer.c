#include <stdio.h>
#include <stdlib.h>
#include <string.h>


#include "./usb_process.h"

typedef enum {
    STM_NULL = 0,
    STM_FrameBAG,
    STM_FrameChecksum
} STM_State;

uint8_t calculateChecksum2(const uint8_t *data, uint16_t dalen) {
    uint8_t checksum = 0;
    for (size_t i = 0; i < dalen; i++) {
        checksum += (uint8_t)data[i];
    }
    checksum = ~checksum;
    return checksum;
}

 
static const uint8_t framehead_x[] = {'U','S','B','T','r','a','n','s','f','o','r','m','s','('};
static const uint8_t frametail_x[] = {')','E','n','d'}; 
static const uint8_t framecheck_x[] = {'[','*','*','*',']','\r','\n'};

void processSerialBytes(uint8_t *serialBuffer, uint32_t bufferLength) 
{
    static uint8_t dataFrame[MAX_BAG_BUFFER_SIZE + 4];
    static size_t frameIndex = 0;
    static uint8_t framehead_i = 0, frametail_i = 0, framecheck_i = 0;
    static uint8_t framecheck_v = 0;
    static uint8_t framecheck_vi = 0;
    static STM_State state = STM_NULL;

    for (size_t i = 0; i < bufferLength; i++) 
    {
        uint8_t currentChar = serialBuffer[i];
        switch (state) {
            case STM_NULL:
            {
                if (currentChar == framehead_x[framehead_i]) {
                    framehead_i++;
                    if(framehead_i >= sizeof(framehead_x)) {
                        framehead_i = 0;
                        state = STM_FrameBAG;
                    }
                    dataFrame[frameIndex++] = currentChar;
                } 
                else if (currentChar == framehead_x[0])
                {
                    framehead_i = 0+1;
                    frameIndex = 0+1;
                }
                else
                { 
                    framehead_i = 0;
                    frameIndex = 0;
                }
            }
            break;

            case STM_FrameBAG:
            {
                dataFrame[frameIndex++] = currentChar;

                if (currentChar == framehead_x[framehead_i]) {
                    framehead_i++;
                    if(framehead_i >= sizeof(framehead_x)) {
                        frameIndex = framehead_i;
                        framehead_i = 0;
                        break;
                    }
                } else {
                    framehead_i = 0;
                }
                if (frameIndex >= MAX_BAG_BUFFER_SIZE) {
                    state = STM_NULL;
                    framehead_i = 0;
                    frametail_i = 0;
                    frameIndex = 0;
                }
                if (currentChar == frametail_x[frametail_i]) {
                    frametail_i++;
                    if(frametail_i >= sizeof(frametail_x)) {
                        frametail_i = 0;
                        framecheck_vi = 0;
                        state = STM_FrameChecksum;
                        break;
                    }
                } else {
                    frametail_i = 0;
                }
            }
            break;

            case STM_FrameChecksum:
            {
                dataFrame[frameIndex++] = currentChar;

                if (currentChar == framehead_x[framehead_i]) {
                    framehead_i++;
                    if(framehead_i >= sizeof(framehead_x)) {
                        frameIndex = framehead_i;
                        framehead_i = 0;
                        state = STM_FrameBAG;
                        break;
                    }
                } else {
                    framehead_i = 0;
                }

                if(framecheck_x[framecheck_i] == '*') 
                {
                    framecheck_i++;
                    if(currentChar < 10) 
                    {
                        if(framecheck_vi == 0) {
                            framecheck_v = currentChar;
                        } else {
                            framecheck_v *= 10;
                            framecheck_v += currentChar;
                        }
                        framecheck_vi++;
                    } 
                    else { 
                        state = STM_NULL;
                        frameIndex = 0;
                        framecheck_i = 0;
                        framecheck_v = 0;
                        framecheck_vi = 0;
                    }
                } 
                else if (currentChar == framecheck_x[framecheck_i]) 
                {
                    framecheck_i++;
                    if(framecheck_i >= sizeof(framecheck_x)) 
                    {
                        if(framecheck_v == calculateChecksum2(dataFrame, frameIndex - sizeof(framecheck_x))) 
                        {
                            uint16_t packLen = frameIndex - sizeof(framehead_x) - sizeof(frametail_x) - sizeof(framecheck_x);
                            processSerialBytes_callback(&dataFrame[sizeof(framehead_x)], packLen);
                        }
                        state = STM_NULL;
                        frameIndex = 0;
                        framecheck_vi = 0;
                        framecheck_i = 0;
                        framecheck_v = 0;
                        break;
                    }
                }
                else {
                    state = STM_NULL;
                    frameIndex = 0;
                    framecheck_i = 0;
                    framecheck_v = 0;
                    framecheck_vi = 0;
                    framehead_i = 0;
                }
            }
            break;
        }
    }
}


uint8_t* packData_staticBuffer(DataPacket_Header* header,uint8_t *data,uint16_t* outPacklen)
{
    static uint8_t dataFrame[MAX_BAG_BUFFER_SIZE + 4];
    uint16_t frameIndex = 0;
    memcpy(&dataFrame[0],&framehead_x[0],sizeof(framehead_x)); 
    frameIndex += sizeof(framehead_x);

    memcpy(&dataFrame[frameIndex],&header[0],sizeof(DataPacket_Header));
    frameIndex += sizeof(DataPacket_Header);

    memcpy(&dataFrame[frameIndex],data,header->packLen);
    frameIndex += header->packLen;
    memcpy(&dataFrame[frameIndex],&frametail_x[0],sizeof(frametail_x));
    frameIndex += sizeof(frametail_x);

    uint8_t checksum = calculateChecksum2(dataFrame, frameIndex);
    uint8_t checksum_0 = (checksum) / 100;
    uint8_t checksum_1 = (checksum - checksum_0 * 100) / 10;
    uint8_t checksum_2 = (checksum - checksum_0 * 100 - checksum_1 * 10) / 1;

    memcpy(&dataFrame[frameIndex],&framecheck_x[0],sizeof(framecheck_x));
    dataFrame[frameIndex + 1] = checksum_0;
    dataFrame[frameIndex + 2] = checksum_1; 
    dataFrame[frameIndex + 3] = checksum_2; 
    frameIndex += sizeof(framecheck_x);

    *outPacklen = frameIndex;
    return dataFrame;
}


