#ifndef __STEER_H__
#define __STEER_H__


#include "stc8a8k64d4.h"

#define  uchar unsigned char
#define  uint unsigned int

void PWM0_Init(void);
void PWM1_Init(void);
void PWM2_Init(void);
void PWM3_Init(void);
void setPWM0(unsigned char degrees);
void setPWM1(unsigned char degrees);
void setPWM2(unsigned char degrees);
void setPWM3(unsigned char degrees);

#endif