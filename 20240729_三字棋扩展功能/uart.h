#ifndef __UART_H__
#define __UART_H__

#include "stc8a8k64d4.h"

#define u8 unsigned char
#define u16 unsigned int

#define ES 0x10		//串口中断使能

#define ES2 0x01	//串口中断使能
#define S2RI 0x01
#define S2TI 0x02

extern u8 xdata UART1_Data1;
extern u8 xdata UART1_Data2;
extern u8 xdata UART1_Data3;
extern u8 xdata UART2_Data;


void UART_Init(void);
void UART1_SendByte(u8 Byte);
void UART1_SendStr(u8 *p);
void UART2_SendByte(u8 Byte);
void UART2_SendData(u8 SHAPE);

#endif