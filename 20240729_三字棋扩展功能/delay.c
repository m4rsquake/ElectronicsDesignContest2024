#include "delay.h"


void Delay_10us(u16 ten_us)
{
	while(ten_us--);	
}

void Delay_1ms(u16 ms)
{
	while(ms--) Delay_10us(100);
}