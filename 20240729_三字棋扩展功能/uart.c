#include "uart.h"
#include "oled.h"

//#define		uchar		unsigned char
//#define		uint		unsigned int
	
#define START_FLAG 0xAA         // 开始标志   
#define FINISH_FLAG 0xff         // 结束标志   

//uart1
#define UART1_BUFFER_SIZE 256 // 定义UART接收缓冲区的大小  
u8 xdata rxBuffer1[UART1_BUFFER_SIZE]; // UART接收缓冲区  
u8 xdata rxBufferIndex1 = 0; // UART接收缓冲区当前索引
u8 xdata receivedByte1;

u8 xdata UART1_Data1;
u8 xdata UART1_Data2;
u8 xdata UART1_Data3;

bit isStartFlagReceived = 0;  

//uart2
#define UART2_BUFFER_SIZE 128 // 定义UART接收缓冲区的大小  
u8 xdata rxBuffer2[UART2_BUFFER_SIZE]; // UART接收缓冲区  
u8 xdata rxBufferIndex2 = 0; // UART接收缓冲区当前索引u8 
u8 xdata receivedByte2;

bit isStartFlagReceived2 = 0; 
u8 xdata UART2_Data;

u8 xdata txBufferIndex2 = 0; // UART2 发送缓冲区当前索引
u8 xdata txBuffer2[UART2_BUFFER_SIZE];  
u8 xdata i;

void UART_Init(void)		//115200bps@11.0592MHz 采用定时器2的溢出
{
	SCON = 0x50;		//串口1 8位数据,可变波特率
	AUXR |= 0x01;		//串口1 选择定时器2为波特率发生器

	S2CON = 0x50;		//串口2 8位数据,可变波特率	
	
	AUXR |= 0x04;		//定时器时钟1T模式
	T2L = 0xE8;			//设置定时初始值
	T2H = 0xFF;			//设置定时初始值
	AUXR |= 0x10;		//定时器2开始计时

	IE |= ES;		    // 1
	IE2 |= ES2;		    //2允许中断
	EA = 1;
}

void UART1(void) interrupt 4
{
	RI = 0;
	receivedByte1 = SBUF;   
    if (isStartFlagReceived) {  
        if (receivedByte1 == FINISH_FLAG) 
			{ // 结束标志  
                UART1_Data1 = rxBuffer1[0];  
                UART1_Data2 = rxBuffer1[1];  
				UART1_Data3 = rxBuffer1[2];  	
            // 重置接收状态  
            rxBufferIndex1 = 0;  
            isStartFlagReceived = 0;  
        } 
          else if (rxBufferIndex1 < UART1_BUFFER_SIZE) 
		{    
				rxBuffer1[rxBufferIndex1++] = receivedByte1;  
        }  
        }  
	else {  
        if (receivedByte1 == START_FLAG) { // 检测到开始标志  
            isStartFlagReceived = 1; // 设置标志，开始接收数据  
        }  
    }   
}

void UART1_SendByte(u8 Byte)		//发送字节 HEX模式
{
	IE &= ~ES;
	
	SBUF = Byte;
	while(TI==0);
	TI = 0;
	
	IE |= ES;
}

void UART1_SendStr(u8 *p)    	//发送字符串
{
	while(*p){
		UART1_SendByte(*p);
		p++;
	}
}

void UART2_SendByte(u8 Byte)		//发送字节 HEX模式
{
	IE2 &= ~ES2;		//关闭中断
	
	S2BUF = Byte;
	while((S2CON & S2TI)==0x00);
	S2CON &= ~S2TI;
	IE2 |= ES2;		//允许中断
}

void UART2_SendData(u8 SHAPE) {  
    // 准备要发送的数据包  
    txBuffer2[txBufferIndex2++] = START_FLAG;  
    txBuffer2[txBufferIndex2++] = SHAPE;  
    txBuffer2[txBufferIndex2++] = FINISH_FLAG;  
      
    // 发送数据  
    for (i = 0; i < txBufferIndex2; i++) {  
        UART2_SendByte(txBuffer2[i]);  
    }  
      
    // 重置发送缓冲区索引  
    txBufferIndex2 = 0;  
}

void UART2(void) interrupt 8
{
	S2CON &= ~S2RI; // 清除UART2接收中断标志  
    receivedByte2 = S2BUF; 
	if (isStartFlagReceived2) {  
        if (receivedByte2 == FINISH_FLAG) {  
							UART2_Data = rxBuffer2[0]; 
							rxBufferIndex2 = 0; 
            isStartFlagReceived2 = 0; // 重置状态  
        } else if (rxBufferIndex2 < UART2_BUFFER_SIZE) {    
            rxBuffer2[rxBufferIndex2++] = receivedByte2;  
        }  
    } 
		else {  
        if (receivedByte2 == START_FLAG) {  
            isStartFlagReceived2 = 1; 
        }  
    }  
}

