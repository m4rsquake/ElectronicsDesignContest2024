#include "Steer.h"
#include "oled.h"
//0.5ms-------------0度； 2.5% 对应函数中占空比为250μs	790
//1.0ms------------45度； 5.0% 对应函数中占空比为500μs	1580
//1.5ms------------90度； 7.5% 对应函数中占空比为750μs	2370
//2.0ms-----------135度； 10.0% 对应函数中占空比为1000μs	3160
//2.5ms-----------180度； 12.5% 对应函数中占空比为1250μs	3950

void PWM0_Init(void)
{
	PWMSET=0x01; //使能PWM模块
	P_SW2=0x80; //允许访问XFR （PWMC在xram中）
	
	PWMCKS=0x06; //选择PWM时钟为 SYSclk/7
	PWMC=0x7b6d; //设置PWM计数器为 31597
	PWM0T1=0;	//设置PWM低电平计数器值
	PWM0T2=0;	//设置PWM高电平计数器值

	PWM0CR=0x80; //使能PWM0
	PWMCFG = 0x01; //PWM计时器开始计数
	P_SW2=0; //禁止访问XFR
}

//1580 Left       790
//2125
//2398
//2670 Straight   
//2900
//3130
//3590 Right      3590

void setPWM0(unsigned char degrees)
{
	float floatReg = 11.166666;   //(3590-1580)/180;11.166666   (3590-790)/180 = 15.5555555 
	uint intReg = 1580;	 //0.5ms of 20ms
	if(	degrees >= 180) 	{degrees = 180;}
	floatReg *= degrees;
	intReg += floatReg;
	intReg += 10;		 //校准用
	//OLED_ShowNum(0,1,intReg,4,16);
	
	P_SW2=0x80;PWM0T1 = intReg;P_SW2=0;
}

void PWM1_Init(void)
{
	PWMSET=0x01; //使能PWM模块
	P_SW2=0x80; //允许访问XFR （PWMC在xram中）
	
	PWMCKS=0x06; //选择PWM时钟为 SYSclk/7
	PWMC=0x7b6d; //设置PWM计数器为 31597
	PWM1T1=0;	//设置PWM低电平计数器值
	PWM1T2=0;	//设置PWM高电平计数器值

	PWM1CR=0x80; //使能PWM0
	PWMCFG = 0x01; //PWM计时器开始计数
	P_SW2=0; //禁止访问XFR
}
void setPWM1(unsigned char degrees)
{
	float floatReg = 11.166666;   //(3590-1580)/180;
	uint intReg = 1580;	 //0.5ms of 20ms
	if(	degrees >= 180) 	{degrees = 180;}
	floatReg *= degrees;
	intReg += floatReg;
	intReg += 10;		 //校准用
	//OLED_ShowNum(0,0,intReg,4,16);
	
	P_SW2=0x80;PWM1T1 = intReg;P_SW2=0;
}

void PWM2_Init(void)
{
	PWMSET=0x01; //使能PWM模块
	P_SW2=0x80; //允许访问XFR （PWMC在xram中）
	
	PWMCKS=0x06; //选择PWM时钟为 SYSclk/7
	PWMC=0x7b6d; //设置PWM计数器为 31597
	PWM2T1=0;	//设置PWM低电平计数器值
	PWM2T2=0;	//设置PWM高电平计数器值

	PWM2CR=0x80; //使能PWM2
	PWMCFG = 0x01; //PWM计时器开始计数
	P_SW2=0; //禁止访问XFR

}
void setPWM2(unsigned char degrees)
{
	float floatReg = 11.166666;   //(3590-1580)/180;
	uint intReg = 1580;	 //0.5ms of 20ms
	if(	degrees >= 180) 	{degrees = 180;}
	floatReg *= degrees;
	intReg += floatReg;
	intReg += 10;		 //校准用
	//OLED_ShowNum(0,0,intReg,4,16);
	
	P_SW2=0x80;PWM2T1 = intReg;P_SW2=0;
}
void PWM3_Init(void)
{
	PWMSET=0x01; //使能PWM模块
	P_SW2=0x80; //允许访问XFR （PWMC在xram中）
	
	PWMCKS=0x06; //选择PWM时钟为 SYSclk/7
	PWMC=0x7b6d; //设置PWM计数器为 31597
	PWM3T1=0;	//设置PWM低电平计数器值
	PWM3T2=0;	//设置PWM高电平计数器值

	PWM3CR=0x80; //使能PWM3
	PWMCFG = 0x01; //PWM计时器开始计数
	P_SW2=0; //禁止访问XFR

}
void setPWM3(unsigned char degrees)
{
	float floatReg = 11.166666;   //(3590-1580)/180;
	uint intReg = 1580;	 //0.5ms of 20ms
	if(	degrees >= 180) 	{degrees = 180;}
	floatReg *= degrees;
	intReg += floatReg;
	intReg += 10;		 //校准用
	//OLED_ShowNum(0,0,intReg,4,16);
	
	P_SW2=0x80;PWM3T1 = intReg;P_SW2=0;
}
