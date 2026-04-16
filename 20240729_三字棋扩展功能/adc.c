#include "adc.h"
#include "stc8a8k64d4.h"
#include "delay.h"
#include "oled.h"
float vcc;
void ADC_init()    //ADC初始化函数
{ 
	ADC_RES=0; 																 //清空结果寄存器高8位
	ADC_RESL=0; 															 //清空结果寄存器低8位
    ADC_CONTR |= 0x80;                         //使能ADC模块
	ADCCFG = 0x20 | (16-4);                //选择数据输出格式为低8位+高4位P1M0 &= ~0x80; P1M1 |= 0x80;   
}
int ADCRead()  
{  
    int res;  
    ADC_CONTR=0xC7;//	_nop_();
	_nop_();
	_nop_();
	while(!(ADC_CONTR & 0x20));                //等待ADC转换完成
	ADC_CONTR &= ~0x20;                        //清除ADC标志
	res = ADC_RES*256+ADC_RESL;									 //结果转换
	return res;
}
void powershow()
{
	int res;
	Delay_1ms(1000);
	res = ADCRead();
	vcc = (res+1.33)/270.5f;
	OLED_ShowString(0,7,"Vcc:",12); 
	OLED_ShowFloat(40,7,vcc,12);
}